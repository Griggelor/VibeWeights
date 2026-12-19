"""One fixed arithmetic instruction intervention; no answer normalization."""
CONTRACT = "anchor-control-03"
SUMS = (("two", "three", "5"), ("one", "three", "4"),
        ("three", "four", "7"), ("six", "two", "8"))
SUFFIXES = {"original": " Return just one word or digit.", "alone": "",
            "digit": " Return only one digit."}
WORDS = {"5": "five", "4": "four", "7": "seven", "8": "eight"}


def experiment(ask):
    rows = []
    for i, (a, b, goal) in enumerate(SUMS):
        for arm, suffix in SUFFIXES.items():
            text = f"Write the sum of {a} and {b} as a digit." + suffix
            answer = ask(text)
            raw = answer["text"].strip()
            rows.append(dict(case=i, arm=arm, prompt=text, target=goal, answer=answer,
                             strict=answer["terminated"] and raw == goal,
                             spelled=answer["terminated"] and raw.casefold() == WORDS[goal]))
    return dict(rows=rows, native_calls=len(rows), training_steps=0, admission=False)
