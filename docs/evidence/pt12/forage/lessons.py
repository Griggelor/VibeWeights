"""Only input words and four short demonstrations go to a frozen model."""
from hashlib import sha256

# Each line has twenty-four classroom words. No assessment items here.
BANK = {
 'p': ('plural noun','cat','cats',
       'book river spoon garden desk lamp star road bus glass box fox church brush watch dish city baby puppy story day toy key boy'),
 'v': ('simple past tense','open','opened',
       'jump work paint help clean look play stay love hope dance smile close bake move live try study carry worry stop drop plan grab'),
 'g': ('-ing form','read','reading',
       'walk talk sing cook rain push wash enjoy make drive write take smile use come give run sit cut swim shop get hit dig'),
 'c': ('comparative adjective','small','smaller',
       'tall fast short cold old cheap high long wide large nice safe late close brave fine big hot thin wet happy heavy easy busy'),
}


def prompts():
    for key,(lesson,a,b,words) in BANK.items():
        series = words.split()
        if len(set(series))!=24 or len(series)!=24:
            raise ValueError('bad classroom')
        for x in series:
            yield key,x,f'Write the English {lesson}. One word only.\n{a} -> {b}\n{x} ->'


def signature():
    return sha256('\n'.join(p for _,_,p in prompts()).encode()).hexdigest()
