"""Teacher-led exploratory sessions. Never included in the frozen benchmark."""
import argparse
import json
from pathlib import Path
from lab01_velocity import WORLDS, velocity


class Classroom:
    def __init__(self, world):
        if world not in WORLDS:
            raise ValueError(world)
        self.sign = 1 if world == "positive" else -1
        self.history = []

    def step(self, line, generate):
        if line == "/reset":
            self.history.clear()
            return dict(event="reset")
        if line.startswith("/observe "):
            parts = line.split()
            if len(parts) not in (3, 4) or (len(parts) == 4 and parts[-1] != "reverse"):
                raise ValueError("use /observe V T [reverse]")
            v, n = map(int, parts[1:3])
            if not (-100 <= v <= 100 and 0 <= n <= 100):
                raise ValueError("outside simulator bounds")
            reverse = len(parts) == 4
            result = velocity(v, n, self.sign, reverse)
            note = f"Lab A: initial velocity {v}, ticks {n}, reversed {reverse}, final velocity {result}."
            self.history.append("Observation: " + note)
            return dict(event="observation", text=note)
        if not line.strip() or line.startswith("/"):
            raise ValueError("enter text, /observe V T [reverse], /reset or /end")
        text = "\n".join(["Fictional physics lesson. State uncertainty if evidence is missing.",
                          *self.history, "Teacher: " + line, "Student:"])
        response = generate(text)
        self.history.extend(["Teacher: " + line, "Student: " + response["text"]])
        return dict(event="answer", prompt=text, answer=response)


def main():
    from probe_native_bootstrap_comparison import load_candidate, model_hash
    from probe_native_private_observation_reception import PARENT, setup
    from probe_scoped_causal_learning import generate, prompt
    parser = argparse.ArgumentParser()
    parser.add_argument("--world", choices=WORLDS, required=True)
    parser.add_argument("--log", type=Path, required=True)
    args = parser.parse_args()
    setup()
    model, tokenizer, info = load_candidate("phi", offline=True)
    if model_hash(model) != PARENT:
        raise RuntimeError("parent mismatch")
    room = Classroom(args.world)

    def answer(text):
        if prompt(tokenizer, text)["input_ids"].shape[1] > 384:
            raise ValueError("context full, use /reset")
        return generate(model, tokenizer, info, text, limit=96)

    with args.log.open("x", encoding="utf-8") as log:
        print(json.dumps(dict(parent=PARENT, world=args.world, exploratory=True)), file=log)
        while True:
            try:
                line = input("Teacher> ")
            except EOFError:
                break
            if line == "/end":
                break
            try:
                result = room.step(line, answer)
            except ValueError as exc:
                print(exc)
                continue
            print(json.dumps(dict(input=line, result=result), ensure_ascii=False), file=log, flush=True)
            print(result.get("answer", result).get("text", "reset"))
    if model_hash(model) != PARENT:
        raise RuntimeError("parent changed")


if __name__ == "__main__":
    main()
