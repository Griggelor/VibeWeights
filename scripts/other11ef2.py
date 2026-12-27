"""PT11EF2 independent person labels, chosen without inspecting model output.

Use ordinary human senses within each pair. The kinship terms include familiar
forms. A vendor sells goods, a tenant rents a home, a backer supports a cause
and an opponent faces someone in a contest. Informal terms are
used in the specific senses noted below. A lexical match cannot establish
that two mentions denote the same person.
"""

PAIRS = (
    ("mother", "mom"),
    ("grandpa", "grandfather"),
    ("father", "dad"),
    ("grandmother", "grandma"),
    ("grandkid", "grandchild"),
    ("child", "kid"),
    ("grownup", "adult"),
    ("baby", "infant"),
    ("buyer", "purchaser"),
    ("vendor", "seller"),
    ("tenant", "renter"),
    ("backer", "supporter"),
    ("opponent", "adversary"),
    ("sovereign", "monarch"),       # reigning individual
    ("burglar", "housebreaker"),    # break-in at a home
    ("firebug", "arsonist"),        # person deliberately setting fires
    ("pirate", "buccaneer"),        # raider at sea
    ("braggart", "boaster"),
    ("idler", "loafer"),
    ("goaltender", "goalie"),       # ice hockey
    ("cheapskate", "skinflint"),
    ("comedian", "comic"),          # comedy performer
    ("overeater", "glutton"),       # habitual excessive eating
    ("prankster", "trickster"),     # player of practical jokes
)

UNKNOWN = (
    "widow", "nephew", "neighbor", "heir", "orphan", "bride",
    "emigrant", "hostage", "voter", "tutor", "surgeon", "sculptor",
)
