"""Runtime projection of an independently validated, bounded perception plan."""
from .qwen3_fragments import _hash
from .social_serial import require
from .social_serial_context import impulse
from .serial_perception_migration import CONTRACT,allocate,slot,encode
from .serial_inherited_assimilation import validate_snapshot
from .managed_serial_application import IMPULSE


def validate_projection(snapshot,snapshot_pin,migration,pin):
    old=validate_snapshot(snapshot,snapshot_pin)
    require(type(migration) is dict and _hash(migration)==pin
        and migration["contract"]==CONTRACT and migration["snapshot_sha256"]==snapshot_pin
        and migration["session"]==snapshot["session"] and migration["checkpoint"]==snapshot["checkpoint"]
        and not migration["runtime_changed"] and not migration["admission_authorized"],
        "perception runtime projection pin")
    observed=migration["observed"];updated=migration["updated"];reg=migration["registry"]
    require(all(type(v) is int and v>0 for v in observed.values())
        and all(type(v) is int and 0<v<=observed.get(k,0) for k,v in updated.items())
        and reg==allocate(map(int,observed),map(int,updated))
        and migration["new_impulse_sha256"]==_hash(["numeric-leading-symbol-registry-v1",reg]),
        "perception runtime registry projection")
    require([(r["owner"],r["peer"]) for r in migration["heads"]]==list(old),
        "perception runtime head slots")
    for row in migration["heads"]:
        prev=old[row["owner"],row["peer"]];want=[0.]*32
        reserved={slot(int(k)) for k in updated}
        require(all(v==0. for i,v in enumerate(prev["weights"]) if i not in reserved),
            "perception runtime unexplained source weight")
        for k in updated:want[reg[k]]=prev["weights"][slot(int(k))]
        require(row["weights"]==want and row["source_revision"]==prev["revision"]
            and row["source_sha256"]==prev["sha256"],"perception runtime exact head projection")
    return reg


def episode_impulse(pop,payload):
    if pop.impulse_source_sha256==IMPULSE:return impulse(payload,"histogram")
    from .serial_inherited_assimilation import InheritedPopulation
    require(type(pop) is InheritedPopulation and pop._migration is not None,
        "perception runtime bound migrated population")
    r=pop._fork_record
    reg=validate_projection(r["snapshot"],r["snapshot_sha256"],r["migration"],r["migration_sha256"])
    require(pop.impulse_source_sha256==r["migration"]["new_impulse_sha256"],
        "perception runtime exact ABI")
    return encode(reg,payload)
