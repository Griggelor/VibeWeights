"""Fixed English word lists for DJ, chosen without querying a model.

The categories refer to how each word is used here. Some forms also admit
other readings. The plural nouns denote people or objects in the scene.
"""

TRAIN_NOUNS = (
    'tables', 'chairs', 'doors', 'windows', 'benches', 'shelves', 'mirrors', 'lamps',
    'trucks', 'bicycles', 'boats', 'buses', 'tents', 'fences', 'gates', 'statues',
    'teachers', 'students', 'artists', 'pilots', 'farmers', 'doctors', 'drivers', 'dancers',
    'boxes', 'baskets', 'bottles', 'bags', 'books', 'cameras', 'paintings', 'posters',
)

TEST_NOUNS = (
    'desks', 'sofas', 'cupboards', 'curtains', 'pillars', 'ladders', 'clocks', 'candles',
    'cars', 'motorcycles', 'ships', 'wagons', 'cabins', 'walls', 'railings', 'fountains',
    'bakers', 'singers', 'musicians', 'tourists', 'reporters', 'actors', 'sailors', 'workers',
    'crates', 'barrels', 'buckets', 'suitcases', 'umbrellas', 'balloons', 'flags', 'signs',
)

TEST_VERBS = (
    'thanks', 'congratulates', 'flatters', 'compliments', 'salutes', 'kisses', 'tickles', 'teases',
    'questions', 'interviews', 'challenges', 'confronts', 'accuses', 'blames', 'insults', 'rebukes',
    'recognizes', 'approaches', 'passes', 'overtakes', 'pushes', 'pulls', 'lifts', 'catches',
    'surprises', 'startles', 'confuses', 'puzzles', 'impresses', 'inspires', 'reassures', 'calms',
)


def forms(a, verb, b, noun):
    """Four affirmative descriptions with a as agent and b as object."""
    return (
        f"Next to {noun} {a} {verb} {b}",
        f"The person among {noun} who {verb} {b} is {a}",
        f"{a} {verb} {b} near {noun}",
        f"It is {b} whom {a} {verb} with {noun} nearby",
    )
