"""Independent PT11EG person labels. Each comment specifies the shared sense.

Register and region can vary. Matching these roles does not establish identity.
"""

PAIRS = (
    ("wrestler", "grappler"),         # competitor in a wrestling bout
    ("angler", "fisherman"),          # man fishing with rod and line
    ("marksman", "sharpshooter"),     # person skilled in precision shooting
    ("victor", "winner"),             # person who wins a contest
    ("cooper", "barrelmaker"),        # maker of wooden barrels
    ("shoemaker", "cordwainer"),      # maker of leather shoes
    ("conscript", "draftee"),         # person called up for compulsory military service
    ("potter", "ceramist"),           # maker of ceramic vessels
    ("oculist", "ophthalmologist"),   # doctor treating eye diseases
    ("captain", "skipper"),           # person in command of a boat
    ("merchant", "trader"),           # person buying and selling goods
    ("culprit", "perpetrator"),       # person who committed a crime
    ("recluse", "hermit"),            # person living in seclusion
    ("seer", "prophet"),              # person said to foresee the future
    ("hitman", "assassin"),           # person hired to kill a particular target
    ("bandit", "robber"),             # outlaw robbing travellers
)

UNKNOWN = (
    "acrobat", "blacksmith", "midwife", "organist",
    "geologist", "shepherd", "judge", "translator",
)
