"""Bounded numeric application boundary for an already admitted native population.

Does not encode language, select experts or supply an oracle. The trusted
host owns the population exclusively and explicitly chooses budgets and
an independent verifier. No automatic resource preparation or fallback.
"""
import json
from .abi import ContractError
from .environment import identifier
from .social_learning import SocialPopulation
from .native_resources import plan_native_resources,prepare_native_resources
from .native_work_budget import normalize as normalize_work
from .native_buffer_budget import normalize as normalize_buffers
from .qwen3_fragments import _hash
from .fragment_multiport import pack_ports

class NativeApplication:
    def __init__(self,population,session,*,oracle,oracle_id,weight_budgets,work_budget,buffer_budget,diagnostic_all_active=False):
        if (not isinstance(population,SocialPopulation) or population.reference_abi!="signed-binary-multiport-v1"
            or population.experimental_policy!="blind-fragment-v1" or not callable(oracle)
            or type(diagnostic_all_active) is not bool):
            raise ContractError("native application contract")
        self.population=population;self.session=identifier(session);self.oracle_id=identifier(oracle_id)
        self._oracle=oracle;self._diagnostic=diagnostic_all_active
        if type(weight_budgets) is not dict or any(type(v) is not int or not 0<=v<2**63 for v in weight_budgets.values()):
            raise ContractError("native application weight budgets")
        self._weights=dict(weight_budgets);self._work=normalize_work(work_budget);self._buffers=normalize_buffers(buffer_budget)
        self._resource_plan()

    def _resource_plan(self):
        plan=plan_native_resources(self.population,self.session)
        if plan["active_unmanaged"] or set(plan["devices"])!=set(self._weights):
            raise ContractError("native application managed device contract")
        if any(row["required_bytes"]>self._weights[d] for d,row in plan["devices"].items()):
            raise ContractError("native application weight budget exceeded")
        return plan

    def prepare(self):
        self._resource_plan()
        return prepare_native_resources(self.population,self.session,budgets=self._weights)

    def run(self,episode,impulse,parts,*,learn=False,recall=True,shots=0,seed=0):
        """Return verified numeric release only; full evidence stays in journal."""
        identifier(episode)
        if type(learn) is not bool or type(recall) is not bool:
            raise ContractError("native application episode options")
        if type(parts) not in (tuple,list) or len(parts)!=self.population.output_width:
            raise ContractError("native application ports")
        payload=pack_ports(parts)
        plan=self._resource_plan()
        if any(v["resident_bytes"]!=v["required_bytes"] for v in plan["devices"].values()):
            raise ContractError("native application explicit preparation required")
        receipt=self.population.run(self.session,episode,impulse,payload,self._oracle,oracle_id=self.oracle_id,
            learn=learn,recall=recall,shots=shots,seed=seed,all_active=self._diagnostic,
            native_work_budget=self._work,native_buffer_budget=self._buffers)
        # Re-read the canonical persisted evidence, not an unverified candidate.
        stored=self.population.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",
            (self.session,episode)).fetchone()
        if stored is None:raise ContractError("native application missing receipt")
        persisted=json.loads(stored[0])
        if _hash(persisted)!=stored[1] or persisted!={k:v for k,v in receipt.items() if k!="historical"}:
            raise ContractError("native application receipt integrity")
        verified=persisted["verified"] is True
        if verified!=(persisted["released"] is not None):raise ContractError("native application release integrity")
        return {"contract":"native-numeric-application-v1","session":self.session,"episode":episode,
                "status":"VERIFIED" if verified else "UNVERIFIED","verified":verified,
                "output":persisted["released"] if verified else None,"receipt_sha256":stored[1],
                "historical":receipt["historical"]}
