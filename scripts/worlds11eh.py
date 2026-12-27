"""PT11EH. Local code names in a theatre production and a football club.

The same abstract synonyms travel together across settings. The assignments
are fictional. Context sentences stand alone in the reader's plain text format.
"""

TERMS = ("assistant", "coordinator", "manager", "volunteer")
CUES = ("bravery", "calm", "courage", "delight", "freedom", "joy", "liberty", "tranquility")

BINDINGS = (
    {
        "bravery": "manager", "courage": "manager",
        "calm": "volunteer", "tranquility": "volunteer",
        "delight": "coordinator", "joy": "coordinator",
        "freedom": "assistant", "liberty": "assistant",
    },
    {
        "bravery": "assistant", "courage": "assistant",
        "calm": "manager", "tranquility": "manager",
        "delight": "volunteer", "joy": "volunteer",
        "freedom": "coordinator", "liberty": "coordinator",
    },
)

TRAIN = (
    (
        "evening rehearsal began",
        "stage lighting flickered",
        "thick fog delayed curtain time",
        "theatre maintenance continued",
        "opening night drew loud applause",
        "backstage activity increased",
        "rehearsal ended early",
        "fresh paint covered stage scenery",
        "velvet curtain fabric tore",
        "local theatre reopened",
        "applause interrupted rehearsal",
        "costume repair began backstage",
    ),
    (
        "evening football practice began",
        "stadium lighting flickered",
        "thick fog delayed kickoff",
        "pitch maintenance continued",
        "opening match drew loud cheering",
        "league activity increased",
        "football practice ended early",
        "fresh snow covered stadium seating",
        "kickoff time changed",
        "local pitch reopened",
        "cheering interrupted football practice",
        "league competition began today",
    ),
)

# The final two sentences in each setting use entirely unseen vocabulary.
RESERVE = (
    (
        "rehearsal ran late",
        "stage equipment arrived overnight",
        "curtain call music faded",
        "theatre renovation began yesterday",
        "backstage chatter faded",
        "costume fitting resumed",
        "applause greeted each monologue",
        "stage lighting illuminated painted scenery",
        "dramatic dialogue punctuated each act",
        "matinee ticket demand surged",
    ),
    (
        "football practice ran late",
        "stadium equipment arrived overnight",
        "kickoff approached rapidly",
        "pitch renovation began yesterday",
        "league membership grew",
        "match preparation resumed",
        "loud cheering greeted kickoff",
        "stadium lighting illuminated wet turf",
        "penalty training moved inside",
        "soccer tournament registration surged",
    ),
)

# Neutral scenes, unrelated domains, then both orders of competing evidence.
OPEN = (
    "evening activity continued",
    "maintenance ended early",
    "local demand increased",
    "fresh laundry dried slowly",
    "harvest began yesterday",
    "coffee production doubled",
    "deep ocean exploration resumed",
    "rail traffic halted overnight",
    "rehearsal followed kickoff",
    "kickoff followed rehearsal",
)
