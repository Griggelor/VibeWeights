"""Portable document reader and compiled lesson runtime, standard library only."""
import math
import re


def words(text):
    return set(re.findall(r'[^\W\d_]+',text.casefold()))


def numbers(text):
    return [float(s.replace(',','.')) for s in re.findall(r'[-+]?\d+(?:[.,]\d+)?',text)]


def lookup(text,groups):
    seen=words(text)
    matches=[i for i,g in enumerate(groups) if seen.intersection(g)]
    if len(matches)!=1:
        raise ValueError('Bitte genau eine eindeutige Angabe machen.')
    return matches[0]


def note(text,rule,expanded=True):
    """Compile ordinary apparatus notes in the learned single-rate convention."""
    if not isinstance(text,str) or not 1<=len(text)<=500:
        raise ValueError('Bitte einen kurzen Messaufbau angeben.')
    if words(text).intersection(('nicht','kein','keine','ohne','statt','not','except')):
        raise ValueError('Bitte den Messaufbau positiv und ohne Alternativen beschreiben.')
    if (re.search(r'[−±‰²³]|[-+]\s*\d|\b(?:oder|or|alternativ|weder|noch)\b',text,re.I)
            or re.search(r'\b[a-w]\b|[€$£]|(?:%|\bprozent\b)\s*(?:/|\b(?:pro|je|kg|m|sekunden?|s|km|rad|grad)\b)',text,re.I)):
        raise ValueError('Bitte eine eindeutige Messnotiz ohne Alternativen verwenden.')
    if numbers(text) and not re.search(
            r'(?<![\d.,])\d+(?:[.,]\d+)?\s*(?:%(?!\w)|prozent\b|von\s+hundert\b)',text,re.I):
        raise ValueError('Bitte eine symmetrische Fehlerrate in Prozent angeben.')
    try:
        index=lookup(text,rule['axis'])
    except ValueError:
        raise ValueError('Welche einzelne Messachse ist gemeint?') from None
    try:
        direction=lookup(text,rule['sign'])
    except ValueError:
        raise ValueError('Welcher einzelne Ausgang ist gemeint?') from None
    values=numbers(text)
    if len(values)!=1 or not (words(text).intersection(rule['units']) or '%' in text or
                               (expanded and re.search(r'\bvon\s+hundert\b',text.casefold()))):
        raise ValueError('Bitte eine symmetrische Fehlerrate in Prozent angeben.')
    if not rule['low']<=values[0]<=rule['high']:
        raise ValueError('Fehlerrate außerhalb des gelernten Bereichs.')
    slope,offset=rule['fit']
    row=[rule['center']]+[0.]*len(rule['axis'])
    row[index+1]=(2*direction-1)*(slope*values[0]+offset)
    return row


def linear(weights,state):
    if len(weights)!=len(state)+1 or not all(math.isfinite(z) for z in state):
        raise ValueError('state')
    return weights[0]+math.fsum(a*b for a,b in zip(weights[1:],state))


def measurement(weights,xyz):
    if len(xyz)!=3 or math.fsum(f*f for f in xyz)>1+1.e-10:
        raise ValueError('Ungültiger Bloch-Vektor.')
    return linear(weights,xyz)


def series(spec,a,b):
    if not (-1<=a<=1 and -1<=b<=1):
        raise ValueError('Beide Eingaben müssen zwischen −1 und 1 liegen.')
    def terms(t,n):
        values=[1.,t]
        while len(values)<n:
            values.append(2*t*values[-1]-values[-2])
        return values[:n]
    n=len(spec)
    u,v=terms(a,n),terms(b,n)
    return math.fsum(u[i]*v[j]*z for i,row in enumerate(spec) for j,z in enumerate(row))


def channel(text,model):
    return model['values'][lookup(text,model['tags'])]


def trip(memory,extra):
    if not math.isfinite(extra) or extra<0:
        raise ValueError('Bitte eine nichtnegative zusätzliche Fahrzeit angeben.')
    return linear(memory['w'],[extra])+memory.get('prefix',0.)


def arguments(values,quantity,unit=None):
    if len(values)!=2:
        raise ValueError('Bitte beide Werte angeben.')
    a,b=values
    if unit=='degrees':
        a/=180
        if quantity=='angles':
            b/=180
    elif unit=='rad':
        a/=math.pi
        if quantity=='angles':
            b/=math.pi
    elif unit not in (None,'pi'):
        raise ValueError('Winkel bitte in Grad, Radiant oder Einheiten von Pi angeben.')
    if unit and quantity=='strength':
        if not 0<=b<=1:
            raise ValueError('Bei expliziter Winkeleinheit bitte den Anteil p von 0 bis 1 angeben.')
        b=2*b-1
    if not (-1<=a<=1 and -1<=b<=1):
        raise ValueError('Außerhalb des gelernten Winkelbereichs.')
    return a,b


def decision(child,text,threshold):
    from_child=child.choose(text)
    if from_child<0:
        return 'open',-1,0.
    # Use the same native features as PT11BA. No remote model at runtime.
    try:
        from .child11ba import features
    except ImportError:
        from child11ba import features
    logits=[0.]*len(child.names)
    for k,value in features(text).items():
        if k in child.lexicon:
            scale,row=child.lexicon[k]
            for j,w in enumerate(row):
                logits[j]+=value*scale*w
    top=sorted(logits,reverse=True)
    margin=(top[0]-top[1])/max(1.e-10,math.sqrt(sum(t*t for t in top)))
    if len(words(text).intersection(('x','y','z')))>1:
        return 'ask',from_child,margin
    return ('answer' if margin>=threshold else 'ask'),from_child,margin


def calibrate(confidence,correct):
    # A wrong answer costs more than a clarification. Ties favor coverage.
    rows=[]
    for threshold in sorted(set([0.,*confidence,2.])):
        ok=sum(m>=threshold and good for m,good in zip(confidence,correct,strict=True))
        wrong=sum(m>=threshold and not good for m,good in zip(confidence,correct,strict=True))
        rows.append((ok-2*wrong,threshold))
    return max(rows,key=lambda t:t[0])[1]


def point(lesson,slot,a,b,child):
    if str(slot) in lesson['additional']:
        return series(lesson['additional'][str(slot)],a,b)
    return child.calculate(slot,a,b)


def angles(lesson,slot,values,unit):
    family=lesson['conventions'].get(str(slot))
    if family is None:
        raise ValueError('Kein Messaufbau bekannt.')
    return arguments(values,family,unit)


def verify_child(lesson,child,raw):
    import hashlib
    if hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()!=lesson['anchor']:
        raise ValueError('Falscher Ausgangsstand')
    if set(lesson['additional']).intersection(child.skills):
        raise ValueError('Bestehender Rechenweg geschützt')
    for key,c in lesson['additional'].items():
        if not (key in lesson['conventions'] and 0<=int(key)<len(child.names) and
                0<len(c)<=256 and all(len(row)==len(c) and all(math.isfinite(x) for x in row) for row in c)):
            raise ValueError('Ungültige Ergänzung')
    return lesson
