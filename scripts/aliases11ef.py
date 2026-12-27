"""Fixed English person labels for PT11EF, independent of any model vocabulary.

Read both columns as human roles in ordinary contemporary English. The intended
sense is local to each pair, e.g. a medical professional or a stage performer.
Regional usage and register can differ. These are lexical matches, not proof
that two mentions in a report identify the same individual.
"""

PAIRS = (
    ("doctor", "physician"),
    ("sailor", "mariner"),
    ("playwright", "dramatist"),
    ("beekeeper", "apiarist"),
    ("lawyer", "attorney"),
    ("singer", "vocalist"),
    ("boxer", "pugilist"),
    ("pilot", "aviator"),
    ("undertaker", "mortician"),
    ("cartographer", "mapmaker"),
    ("magician", "conjurer"),
    ("hairdresser", "hairstylist"),
    ("pharmacist", "druggist"),
    ("mountaineer", "alpinist"),
    ("shipbuilder", "shipwright"),
    ("violinist", "fiddler"),
    ("cyclist", "bicyclist"),
    ("colleague", "coworker"),
    ("novice", "beginner"),
    ("prisoner", "inmate"),
    ("spectator", "onlooker"),
    ("friend", "pal"),
    ("enemy", "foe"),
    ("kidnapper", "abductor"),
)

UNKNOWN = (
    "baker", "plumber", "accountant", "dancer", "librarian", "farmer",
    "dentist", "tailor", "architect", "journalist", "miner", "astronomer",
)
