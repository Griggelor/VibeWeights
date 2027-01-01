"""PT12G. Independent examples in English and German, identical for both checkpoints."""
from pathlib import Path
import json
import sys
from observe import observe

EXAMPLES = {
    'capital': ('Country','Capital',[('France','Paris'),('Germany','Berlin'),('Japan','Tokyo')]),
    'symbol': ('Element','Symbol',[('hydrogen','H'),('oxygen','O'),('iron','Fe')]),
    'german': ('English','Deutsch',[('dog','Hund'),('water','Wasser'),('book','Buch'),
                          ('cat','Katze'),('house','Haus'),('apple','Apfel'),('tree','Baum')]),
}


def examples(tokenizer,path):
    requests = json.loads(path.read_bytes())
    for d,q in dict.fromkeys(map(tuple,sum((requests[k] for k in ('probes','active','fixed')),[]))):
        x,y,examples = EXAMPLES[d]
        prefix = ''.join(f'{x}: {word}\n{y}: {answer}\n\n' for word,answer in examples)
        yield d,q,prefix+f'{x}: {q}\n{y}:'


if __name__=='__main__':
    which = sys.argv[1]
    result = observe(which,Path(__file__).with_name('requests.json'),lambda t,p:list(examples(t,p)))
    result['protocol'] = 'PT12G-examples'
    Path('retry-'+which+'.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False,
                                    sort_keys=True,separators=(',',':'))+'\n','utf8')
