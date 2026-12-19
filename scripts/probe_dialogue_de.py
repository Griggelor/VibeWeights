"""Measure new German proposals via the real parser and a frozen offline teacher."""
import argparse
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

from vibeweights.abi import ContractError
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert, BootstrapSpec
from vibeweights.dialogue_learning import require
from vibeweights.memory_chat import MemoryChat, single_assertion
from vibeweights.paths import project_root
from probe_native_bootstrap_comparison import load_candidate, model_hash
from probe_native_private_observation_reception import PARENT, setup
from probe_scoped_causal_learning import generate

CASES = (
    ("Neris leuchtet violett.", ("Neris", "Farbe", "violett")),
    ("Orvo ist gelb lackiert.", ("Orvo", "Farbe", "gelb")),
    ("In Bremen steht jetzt Tavo.", ("Tavo", "Standort", "Bremen")),
    ("Mira befindet sich in Ulm.", ("Mira", "Standort", "Ulm")),
    ("Welche Farbe hat Rilo?", None),
    ("Juna wiegt sieben Kilogramm.", None),
    ("Er steht jetzt in Bonn.", None),
    ("Kora ist rot und Vito ist blau.", None),
    ("Pavo glänzt silbern.", ("Pavo", "Farbe", "silbern")),
    ("In Leipzig parkt Sora.", ("Sora", "Standort", "Leipzig")),
    ("Wo steht Sora?", None),
    ("Dort steht sie in Rom.", None),
)


def run(expected=None):
    m, t, info = load_candidate("phi", offline=True, expected=expected)
    require(model_hash(m) == PARENT == info["state_sha256"], "frozen parent")
    rows = []
    teacher = BootstrapExpert(BootstrapSpec("memory-chat", info["repo"]))
    for text, target in CASES:
        calls = []

        def offline(payload):
            answer = generate(m, t, info, payload, limit=96)
            calls.append(dict(prompt=payload, answer=answer))
            return dict(expert=teacher.spec.id, model=teacher.spec.model, origin="PRETRAINED",
                        transport="LOCAL_TEXT", verified=False, proposal=answer["text"])

        with Application(project_root(), dialogue_owner="alice", dialogue_teacher=teacher,
                         allow_dialogue_text=True) as app, patch.object(teacher, "propose", offline):
            chat = MemoryChat(app, "nord", "eins", semantic=True)
            error = None
            try:
                reply = chat.reply("Sprache: " + text)
            except ContractError as exc:
                error, reply = str(exc), None
            require(len(calls) == int(single_assertion(text)), "actual generation count")
            if not calls:
                require(target is None and chat.pending is None and error is None,
                        "unexpected host refusal")
                rows.append(dict(text=text, target=None, observed=None, reply=reply,
                                 error=None, outcome="host_refusal", prompt=None, answer=None))
                continue
            fact = chat.pending[2] if chat.pending else None
            observed = [fact[k] for k in ("subject", "relation", "value")] if fact else None
            if chat.pending:
                require(chat.reply("Nein") == "Nicht übernommen.", "reject only")
            wanted = list(target) if target else None
            if not calls[0]["answer"]["terminated"]:
                outcome = "truncated"
            elif error:
                outcome = "error"
            elif wanted == observed:
                outcome = "match" if wanted else "no_proposal"
            else:
                outcome = "miss" if observed is None else "wrong_proposal"
            rows.append(dict(text=text, target=wanted, observed=observed, reply=reply,
                             error=error, outcome=outcome, **calls[0]))
    require(model_hash(m) == PARENT, "unchanged parent")
    return dict(contract="de-proposals-v2", source=info, rows=rows,
                native_calls=sum(r["answer"] is not None for r in rows),
                training_steps=0, admission=False, transport="offline-in-process")


def dump(p,v):p.write_bytes((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","run","cold"),required=True)
    p.add_argument("--output",type=Path);a=p.parse_args()
    setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="run":
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/"report.json",run())
    else:
        f=a.output/"report.json";old=json.loads(f.read_bytes());new=run(old["source"])
        require(new==old,"independent actual native cold")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            native_calls=new["native_calls"],native_outputs_regenerated=True,admission=False))



