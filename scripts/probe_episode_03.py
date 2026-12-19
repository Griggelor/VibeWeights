"""Fresh synthetic German conversation, then journal-only checks in another process."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from vibeweights.abi import ContractError
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert, BootstrapSpec
from vibeweights.dialogue_learning import require
from vibeweights.memory_chat import MemoryChat
from vibeweights.paths import project_root
from probe_native_bootstrap_comparison import load_candidate, model_hash
from probe_native_private_observation_reception import PARENT, setup
from probe_scoped_causal_learning import generate


def reopened(path):
    with Application(project_root(), journal_path=path, dialogue_owner="ada") as app:
        chat = MemoryChat(app, "nord", "neu")
        other = MemoryChat(app, "sued", "anders")
        return [chat.reply("Und die Farbe?"), chat.reply("Welche Farbe hat Fino?"),
                chat.reply("Wo ist Fino?"), chat.reply("Welche Farbe hat Lira?"),
                other.reply("Welche Farbe hat Fino?"), other.reply("Wo ist Fino?")]


def run(expected=None):
    m, t, info = load_candidate("phi", offline=True, expected=expected)
    require(model_hash(m) == PARENT == info["state_sha256"], "parent identity")
    teacher = BootstrapExpert(BootstrapSpec("memory-chat", info["repo"]))
    calls, proposals, transcript = [], [], []

    def offline(payload):
        answer = generate(m, t, info, payload, limit=96)
        calls.append(dict(prompt=payload, answer=answer))
        return dict(expert=teacher.spec.id, model=teacher.spec.model, origin="PRETRAINED",
                    transport="LOCAL_TEXT", verified=False, proposal=answer["text"])

    def say(chat, text):
        try:
            reply = chat.reply(text)
        except ContractError as error:
            reply = "ERROR " + str(error)
        transcript.append(dict(world=chat.world, text=text, reply=reply))
        return reply

    def propose(chat, utterance, subject, relation, value, accept=True):
        target = dict(subject=subject, relation=relation, value=value)
        n = len(calls)
        say(chat, "Sprache: " + utterance)
        require(len(calls) == n + 1, "one native generation")
        fact = chat.pending[2] if chat.pending else None
        match = fact == target and calls[-1]["answer"]["terminated"]
        decision = "Ja" if match and accept else "Nein"
        result = say(chat, decision) if chat.pending else None
        proposals.append(dict(target=target, actual=fact, match=match, requested=accept,
                              decision=decision if chat.pending or result else None, reply=result))

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "episode.sqlite"
        with Application(project_root(), journal_path=path, dialogue_owner="ada",
                         dialogue_teacher=teacher, allow_dialogue_text=True) as app, \
                patch.object(teacher, "propose", offline):
            north = MemoryChat(app, "nord", "eins", semantic=True)
            south = MemoryChat(app, "sued", "zwei", semantic=True)
            propose(north, "Fino leuchtet orange.", "Fino", "Farbe", "orange")
            propose(north, "In Kiel steht Fino.", "Fino", "Standort", "Kiel")
            propose(north, "Lira ist rosa gestrichen.", "Lira", "Farbe", "rosa")
            say(north, "Heute scheint die Sonne.")
            ask = say(north, "Welche Farbe hat sie?")
            chosen = say(north, "Fino")
            propose(north, "Fino ist jetzt gelb.", "Fino", "Farbe", "gelb", False)
            after_no = say(north, "Welche Farbe hat Fino?")
            propose(north, "Fino ist jetzt blau.", "Fino", "Farbe", "blau")
            after_yes = say(north, "Welche Farbe hat Fino?")
            foreign = say(south, "Welche Farbe hat Fino?")
            propose(south, "Fino strahlt rot.", "Fino", "Farbe", "rot")
        child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--phase",
                                "reopen", "--output", str(path)], check=True,
                               stdout=subprocess.PIPE)
        recalled = json.loads(child.stdout)
    checks = dict(clarified=ask.startswith("Welches Objekt"), chosen=chosen == "orange",
                  rejected=after_no == "orange", corrected=after_yes == "blau",
                  isolated=foreign == "Unbekannt.", reset=recalled[0].startswith("Welches Objekt"),
                  saved=recalled[1] == "blau", location=recalled[2] == "Kiel",
                  retained=recalled[3] == "rosa", counterworld=recalled[4] == "rot",
                  no_leak=recalled[5] == "Unbekannt.")
    require(model_hash(m) == PARENT, "no update")
    return dict(contract="de-episode-03", source=info, calls=calls, proposals=proposals,
                transcript=transcript, recalled=recalled, checks=checks, native_calls=len(calls),
                training_steps=0, admission=False)


def dump(p,v):p.write_bytes((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","run","cold","reopen"),required=True)
    p.add_argument("--output",type=Path);a=p.parse_args()
    if a.phase=="reopen":
        print(json.dumps(reopened(a.output)))
        sys.exit(0)
    setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="run":
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/"report.json",run())
    else:
        f=a.output/"report.json";old=json.loads(f.read_bytes());new=run(old["source"])
        require(new==old,"independent actual native cold")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            native_calls=new["native_calls"],native_outputs_regenerated=True,admission=False))



