"""Independent examiner for the six-switch tasks.

The order of bits is red, blue, green, yellow, white, black.  The
examiner must be kept separate from any learner and its training inputs.
"""

TASKS = tuple(f"t{i}" for i in range(8))


def _bits(x):
    if not isinstance(x, str) or len(x) != 6 or any(c not in "01" for c in x):
        raise ValueError("a question must be a string of exactly six bits")
    return tuple(int(c) for c in x)


def label(task, x):
    """Return the binary ground truth for one opaque task and question."""
    if task not in TASKS:
        raise ValueError(f"unknown task: {task!r}")
    red, blue, green, yellow, white, black = _bits(x)
    results = (
        red,
        1 - blue,
        green & yellow,
        white | black,
        red ^ green,
        blue if yellow else black,
        int(red + blue + white >= 2),
        red & (green | white),
    )
    return results[int(task[1:])]


def score(predictions, questions):
    """Count right, wrong, blank and actual positives per supplied task.

    Questions must be unique. Each prediction list is aligned to questions;
    None denotes an unanswered question. Positives counts ground-truth ones,
    including those for which the prediction is blank.
    """
    questions = list(questions)
    for x in questions:
        _bits(x)
    if len(set(questions)) != len(questions):
        raise ValueError("questions must be unique")
    scores = {}
    for task, answers in predictions.items():
        if task not in TASKS:
            raise ValueError(f"unknown task: {task!r}")
        if len(answers) != len(questions):
            raise ValueError(f"prediction count does not match questions for {task}")
        counts = {"right": 0, "wrong": 0, "blank": 0, "positives": 0}
        for answer, x in zip(answers, questions):
            if answer is not None and (type(answer) is not int or answer not in (0, 1)):
                raise ValueError("predictions must be 0, 1 or None")
            truth = label(task, x)
            counts["positives"] += truth
            counts["blank" if answer is None else "right" if answer == truth else "wrong"] += 1
        scores[task] = counts
    return scores


if __name__ == "__main__":
    from itertools import product

    questions = ["".join(bits) for bits in product("01", repeat=6)]
    for x in questions:
        def flip(index):
            return x[:index] + ("1" if x[index] == "0" else "0") + x[index + 1:]

        # Flip invariances and complement relations, checked for all inputs.
        for task, irrelevant in {
            "t0": (1, 2, 3, 4, 5), "t1": (0, 2, 3, 4, 5),
            "t2": (0, 1, 4, 5), "t3": (0, 1, 2, 3),
            "t4": (1, 3, 4, 5), "t5": (0, 2, 4),
            "t6": (2, 3, 5), "t7": (1, 3, 5),
        }.items():
            for i in irrelevant:
                assert label(task, x) == label(task, flip(i))
        assert label("t0", x) != label("t0", flip(0))
        assert label("t1", x) != label("t1", flip(1))
        assert label("t4", x) != label("t4", flip(0))
        assert label("t4", x) != label("t4", flip(2))
        assert label("t5", x) == int(x[1 if x[3] == "1" else 5])
        assert label("t2", x) == int(x[2:4] == "11")
        assert label("t3", x) == int(x[4:6] != "00")
        assert label("t6", x) == int(sum(x[i] == "1" for i in (0, 1, 4)) > 1)
        assert label("t7", x) == int(x[0] == "1" and (x[2] == "1" or x[4] == "1"))
    assert [sum(label(t, x) for x in questions) for t in TASKS] == [32, 32, 16, 48, 32, 32, 32, 24]
    assert score({"t0": [0, 0, None]}, ["000000", "100000", "111111"]) == {
        "t0": {"right": 1, "wrong": 1, "blank": 1, "positives": 2}
    }
    for predictions, qs in [({"t0": [0, 1]}, ["000000", "000000"]),
                            ({"t0": [0]}, ["000000", "100000"]),
                            ({"t0": [2]}, ["000000"]),
                            ({"t8": [0]}, ["000000"]),
                            ({"t0": [0]}, ["00000x"])]:
        try:
            score(predictions, qs)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input was accepted")
    print("examiner: all checks passed")
