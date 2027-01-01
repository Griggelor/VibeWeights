"""Public classroom inputs, no grading routine."""
from hashlib import sha256
from random import Random

RULES = (
    "Is red on?",
    "Is blue off?",
    "Are green and yellow both on?",
    "Is at least one of white and black on?",
    "Are red and green in different states?",
    "If yellow is on, look at blue. Otherwise look at black. Is the selected switch on?",
    "Are at least two of red, blue and white on?",
    "Is red on and also at least one of green and white on?",
)
COLORS = ('red','blue','green','yellow','white','black')


def split():
    # Keep complementary rows in the same partition.
    items = list(range(32))
    Random(120501).shuffle(items)
    words = [f'{v:06b}' for i in items for v in (i,63-i)]
    return words[:24],words[24:32],words[32:]


def questions():
    rows = []
    for i,question in enumerate(RULES):
        for x in split()[0]:
            state = ', '.join(name+' '+('on' if bit=='1' else 'off')
                              for name,bit in zip(COLORS,x,strict=True))
            prompt = ("Read the switches and choose A for no or B for yes.\n"
                      "Switches: red on, blue off.\nIs blue on?\nAnswer: A\n"
                      "Switches: blue on, red off.\nIs blue on?\nAnswer: B\n"
                      f"Switches: {state}.\n{question}\nAnswer:")
            rows.append(('t'+str(i),x,prompt))
    return rows


def signature():
    return sha256('\n'.join(p for _,_,p in questions()).encode()).hexdigest()
