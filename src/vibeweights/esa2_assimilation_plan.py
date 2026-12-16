"""Separate ESA2a grant and schema boundary; never accepts ESA1a material."""
from .esa_matched_scope_cohort import TASKS,manifest
from .esa_material_plan import _build_plan
from .esa_assimilation_plan import _verify_plan,arm_factors

SCHEMA="esa2b.frozen-material-plan.v1"

def _grants(records):
    if set(records)!=set(TASKS) or any(records[t].get("grant_sha256")!=manifest(t)["sha256"]
            or records[t].get("qualified") is not True for t in TASKS):
        raise ValueError("two qualified exact ESA2a grants required")

def build_plan(records,factors):
    _grants(records)
    return _build_plan(records,factors,manifest,SCHEMA)

def verify_plan(plan,arrays,records):
    _grants(records)
    return _verify_plan(plan,arrays,records,SCHEMA)
