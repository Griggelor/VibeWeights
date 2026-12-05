"""Reconstruct the actual pinned historical corpora without native inference."""
import json
import sys
from vibeweights.abi import ContractError
from vibeweights.fixture_memo import fixture_cache
from vibeweights.qwen3_fragments import _hash
from vibeweights import continual_graph_experiment as canonical
from vibeweights import serial_mixed_prior_fixtures as legacy
from probe_graph_social_serial_mixed import fixtures as mixed
from probe_graph_social_serial_consent import fixtures as consent
from probe_graph_social_serial_context import fixtures as context
from probe_graph_social_serial_discovery import fixtures as discovery
from probe_graph_social_serial_adaptation import fixtures as adaptation
from probe_graph_native_qualification import fixtures as qualified

PINS={
    "dev166":(mixed,4706,240,"2519f96fceff4d80478531edb2281eaf4f0757a227f8213421c1bc42a4da0d2b"),
    "dev167":(consent,4898,96,"4a0d64a0ec2e62e7cc44e4dc29369a75e35b8acde4d818cbcea7ff243509dc2e"),
    "dev168":(context,4994,192,"7bffb548b7ac5a30ab1dd0084914771bd26a593a5a3877044ac27e53cd542907"),
    "dev170":(discovery,5298,224,"c5a4c7fd6a85b73d6c1fc1bc9eb29395dbd2580e660749eb4e510ba8560c5c98"),
    "dev171":(adaptation,5490,336,"67018bfd43735776eb50d5364cd37b1d807ec145e8fe92640e004ba50faf92b0"),
}
QUALIFIED_PIN="846c373d302a4c96f745387f33b3ccbb8e53822e6eb8b63b6a2e035b6633e140"

def require(ok,why):
    if not ok:raise ContractError(why)

def main():
    for name in ("RETENTION_PLAN","PLAN","HELD_PLAN","draw_second","audit_second","histories"):
        require(getattr(legacy,name) is getattr(canonical,name),"noncanonical fixture "+name)
    report={}
    with fixture_cache(max_entries=128,share_nested=True):
        for key,(factory,prior,count,pin) in PINS.items():
            print('audit start',key,file=sys.stderr,flush=True)
            rows,n=factory()
            actual=sum(len(v) for v in rows.values()) if type(rows) is dict else len(rows)
            require(n==prior and actual==count and _hash(rows)==pin,"historical corpus changed "+key)
            report[key]={"prior":n,"rows":actual,"sha256":pin}
            print('audit verified',key,pin,file=sys.stderr,flush=True)
        print('audit start dev169',file=sys.stderr,flush=True)
        q=qualified()
        require(len(q["qualification"])==48 and len(q["held"])==96 and _hash(q)==QUALIFIED_PIN,"qualified corpus changed")
        report["dev169"]={"prior":5154,"rows":144,"sha256":QUALIFIED_PIN}
    print(json.dumps({"status":"COMPLETED","contract":"canonical-historical-fixture-audit-v1","native_inference":False,
        "corpora":report},indent=2))
if __name__=="__main__":main()
