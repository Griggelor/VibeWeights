"""PT12F. Ask exactly the previously selected questions through native chat."""
import json
from pathlib import Path
from observe import observe

TEMPLATES = {
    'capital':'What is the capital city of {}? Answer only with the English name of the city, without punctuation.',
    'symbol':'What is the chemical symbol for {}? Output only the symbol.',
    'german':"Translate the English noun '{}' into German. Output just the German noun, without article, explanation, quotes or punctuation.",
}


def chat(tokenizer,path):
    requests = json.loads(path.read_bytes())
    seen = {}
    for name,n in (('probes',36),('active',42),('fixed',42)):
        keys = [tuple(k) for k in requests[name]]
        if len(set(keys))!=n or len(keys)!=n:
            raise ValueError('invalid requests')
        for d,q in keys:
            messages = [{'role':'user','content':TEMPLATES[d].format(q)}]
            seen[d,q] = tokenizer.apply_chat_template(messages,tokenize=False,
                                      add_generation_prompt=True,enable_thinking=False)
    return [(d,q,p) for (d,q),p in seen.items()]


if __name__=='__main__':
    data = observe('instruct',Path(__file__).with_name('requests.json'),chat)
    data['protocol'] = 'PT12F-chat'
    Path('chat.json').write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,
                                    sort_keys=True,separators=(',',':'))+'\n','utf8')
