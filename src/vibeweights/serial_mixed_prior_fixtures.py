"""Compatibility imports for historical serial fixture scripts.

The parallel dev166 and dev170 branches originally copied the dev165
generator. Both lineages are integrated now. Keep the historical module
name for stacked candidates, but make canonical fixture generation the
only implementation. No inference dependency or changed fixture recipe.
"""
from .continual_graph_experiment import (
    RETENTION_PLAN,SEEDS_DATA,PRIOR,PLAN,HELD_PLAN,
    require,boundary,second_label,draw_second,audit_second,histories,
)
