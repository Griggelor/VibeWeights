"""PT10D/E. Cross-world calibration and two connected synthetic courses."""
from itertools import product
import json
from pathlib import Path
import tempfile

from trial_rates07 import examples, pretrain
from trial_school10 import SEEDS, probability, teach
from vibeweights.curriculum10 import Calibration, Curriculum, transform
from vibeweights.school10 import digest, require

COURSES = {"sequence": ("old_a","old_b","new"), "joint": ("new","old_b","old_a")}
WORLDS = {"home": (1,2,3), "west": (-2,3,1), "east": (3,-1,-2)}
BASIS = ((1,0,0),(0,1,0),(0,0,1))
PAIRS = tuple(product((0,1),repeat=2))


def lessons(name):
    graph = Curriculum(COURSES[name])
    # Instructor supplies worked subproblems only. No composed item is taught.
    mid = (0,1,1,0) if name == "sequence" else (0,0,0,1)
    final = (0,1,1,0)
    def demos(answers):
        return tuple((*pair, y) for pair,y in zip(PAIRS,answers,strict=True))
    stage = graph.teach("middle",name+"-1",demos(mid))
    course = stage.teach("final",name+"-2",demos(final))
    revised = course.withdraw(name+"-2").teach("final",name+"-3",demos((1,0,0,1)))
    return course, revised


def calibrate(world, count):
    return Calibration.infer(world, [(world,x,transform(x,WORLDS[world])) for x in BASIS[:count]])


def exam(name, seed):
    data = [examples(s,"curriculum10-"+name,128,seed) for s in COURSES[name]]
    for triple in zip(*data,strict=True):
        signals = {s:tuple(x[:3]) for s,(x,_) in zip(COURSES[name],triple,strict=True)}
        bits = tuple(y for _,y in triple)
        a,b,c = bits
        mid = int(a != b) if name == "sequence" else int(a+b == 2)
        yield signals, (bits, mid, int(mid != c))


def measure(name, seed, start, model):
    course, revised = lessons(name)
    counters = dict(prior=0, basic=[0]*3, middle=0, final=0, positive=0,
                    all_basic_correct=0, final_despite_error=0, blocked=[0]*3)
    transfers = {}
    home = calibrate("home",3)
    def predict(net):
        return lambda s,x: int(probability(net,s,x) >= .5)
    calibration = {}
    for world in ("east","west"):
        calibration[world] = (Calibration.infer(world, [(world,x,x) for x in BASIS]),
                              calibrate(world,1), calibrate(world,3))
        transfers[world] = dict(blind=0, partial_answers=0, restored=0,
                                identical=0, changed_rule=0, retaught=0)
    for signals,(truth,mid,y) in exam(name,seed):
        result = course.solve(signals,home,"home",predict(model))
        bits, intermediate, output = result
        counters["positive"] += y
        counters["prior"] += course.solve(signals,home,"home",predict(start))[2] == y
        counters["middle"] += intermediate == mid
        counters["final"] += output == y
        counters["all_basic_correct"] += bits == truth
        counters["final_despite_error"] += bits != truth and output == y
        for i,subject in enumerate(course.subjects):
            counters["basic"][i] += bits[i] == truth[i]
            subset = {s:v for s,v in signals.items() if s != subject}
            blocked = course.solve(subset,home,"home",predict(model))[2] is None
            require(blocked, "missing prerequisite accepted")
            counters["blocked"][i] += blocked
        for world, stat in transfers.items():
            foreign = {s:transform(x,WORLDS[world]) for s,x in signals.items()}
            blind, partial, full = calibration[world]
            stat["blind"] += course.solve(foreign,blind,world,predict(model))[2] == y
            unknown = course.solve(foreign,partial,world,predict(model))[2]
            require(unknown is None, "incomplete calibration accepted")
            stat["partial_answers"] += unknown is not None
            restored = course.solve(foreign,full,world,predict(model))
            require(restored == result, "failed to recover original predictions")
            stat["identical"] += restored == result
            stat["restored"] += restored[2] == y
            stat["changed_rule"] += restored[2] == 1-y
            stat["retaught"] += revised.solve(foreign,full,world,predict(model))[2] == 1-y
    return dict(home=counters, transfer=transfers)


def run():
    courses = {name:[] for name in COURSES}
    with tempfile.TemporaryDirectory() as tmp:
        for seed in SEEDS:
            start = pretrain(seed)
            model, cost, _ = teach(Path(tmp)/f"{seed}.db",start,seed,"direct11")
            require(cost["units"] == 528, "incorrect training budget")
            frozen = digest([start,model])
            for name in COURSES:
                courses[name].append(measure(name, seed, start, model))
            require(digest([start,model]) == frozen, "exam updated the model")
    passed = all(100*sum(r["home"]["final"] for r in rows) >= 85*128*len(rows)
                 for rows in courses.values())
    return dict(protocol="PT10DE", subjects=COURSES, worlds=WORLDS, seeds=SEEDS,
                tasks_per_course_seed=128, courses=courses, both_reach_85_percent=passed)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":"), allow_nan=False))
