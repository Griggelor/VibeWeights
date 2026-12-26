"""Optional Studio access, with explicit clarification and unit conversion."""
import math,re
from .compiler11bb import point,trip,note,measurement,decision,angles
from .dialog11ay import answer,parse,NUMBER


def lab(model,child,extension,text,confirm=None):
    if not isinstance(text,str) or not 1<=len(text.strip())<=500:
        raise ValueError('Bitte eine kurze Frage stellen.')
    text=text.strip()
    def result(value,source,detail):
        if not math.isfinite(value):
            raise ValueError('Ungültiger Wert.')
        return dict(kind='result',reply=f'{value:.7g}'.replace('.',','),value=value,source=source,
                    reader='lab',proposed=True,method=detail)
    def ask(q,slot=None):
        return dict(kind='missing',reply=q,confirm=slot)
    def numeric(t):
        values=t.split()
        if any(not re.fullmatch(NUMBER,part) for part in values):
            raise ValueError('Bitte Zahlen mit Leerzeichen trennen.')
        return [float(part.replace(',','.')) for part in values]
    if text.casefold().startswith('messnotiz '):
        desc,sep,xyz=text[10:].partition('|')
        if not sep:
            return ask('Welcher Bloch-Vektor gehört dazu? Bitte nach | drei Komponenten angeben.')
        try:
            w=note(desc,extension['reader'])
        except ValueError as e:
            return ask(str(e))
        x=numeric(xyz)
        y=measurement(w,x)
        return result(y,'Messnotiz · symmetrischer Anzeigefehler',
                      'p = %.3g %+.3g x %+.3g y %+.3g z'%tuple(w))
    if text.casefold().startswith('filmszene '):
        arguments,sep,duration=text.split(maxsplit=1)[1].partition('|')
        values=numeric(arguments)
        if len(values)!=2 or not values[0].is_integer() or not 1<=values[0]<=len(extension['motion']):
            return ask('Welche Szene von 1 bis 9 und wie viele zusätzliche Sekunden?')
        index=int(values[0])-1
        data=extension['motion'][index]
        origin=data['w'][0]+data['prefix']
        if str(index) in extension['caution']:
            heard=extension['caution'][str(index)]
            if not sep or not re.fullmatch('[1-9]',duration.strip()):
                return ask(f'Ich habe {heard} Sekunden verstanden. Bitte die Fahrzeit nach | ergänzen.')
            origin+=data['w'][1]*(int(duration.strip())-heard)
        elif sep:
            return ask('Diese Szene hat keine offene Zeitangabe. Bitte den Zusatz weglassen.')
        if values[1]<0 or not math.isfinite(values[1]):
            raise ValueError('Bitte eine nichtnegative zusätzliche Fahrzeit angeben.')
        return result(origin+values[1]*data['w'][1],'Ortsprognose in Metern',
                      'x(t) = %.3f %+.1f t. Hörfehler sind möglich.'%(origin,data['w'][1]))
    previous=answer(model,text)
    if previous.get('direct') or previous['kind']=='info':
        return previous
    # Reject incompatible axes and suffixes before fallible free routing.
    if (re.search(r'\b(?:pauli|achse)\s*[- ]?\s*[a-w]\b|\b[a-w][ -](?:achse|messung)\b',text,re.I)
            or re.search(r'[−±‰²³€$£]|\b(?:oder|statt|nicht|kein|ohne)\b',text,re.I)
            or re.search(r'\d\s*(?!(?:grad|rad(?:iant)?|pi|π)\b)[^\W\d_]', text, re.I)):
        return ask('Bitte Achse, Vorzeichen und Einheit eindeutig angeben.')
    cue,values=parse(text)
    tokens=re.findall(r'\b(?:grad|rad|radiant|pi)\b|°|π',cue.casefold())
    if len(set(tokens))>1:
        return ask('Bitte für beide Winkel dieselbe Einheit angeben.')
    if re.search(r'\b(?:gon|mrad|degrees|turns|rpm)\b|%',cue,re.I):
        return ask('Welche Winkel sind gemeint? Ich kenne Grad, rad und Pi.')
    unit=None if not tokens else {'grad':'degrees','°':'degrees','rad':'rad','radiant':'rad','π':'pi','pi':'pi'}[tokens[0]]
    cue=re.sub(r'\b(?:grad|rad|radiant|pi)\b|°|π',' ',cue,flags=re.I).strip()
    if not cue:
        return ask('Welche Messung ist gemeint?')
    if len(set(re.findall(r'\b[xyz]\b',cue.casefold())))>1:
        return ask('Bitte eine einzelne Messachse nennen.')
    action,i,_=decision(child,cue,extension['threshold'])
    if i<0:
        return ask('Welche Messgröße möchtest du bestimmen?')
    source=child.names[i]
    if action!='answer' and not (type(confirm) is int and confirm==i):
        return ask(f'Meinst du „{source}“? Bitte bestätigen oder genauer beschreiben.',i)
    if source in model.work.known:
        if unit is not None:
            return ask('Welche physikalische Messgröße ist gemeint?')
        r=answer(model,text,propose=lambda _:source)
        if r.get('proposed'):
            r['reader']='lab'
        return r
    family=extension['conventions'].get(str(i))
    if not family:
        return ask('Diesen Messaufbau kenne ich noch nicht.')
    if len(values)!=2:
        return ask('Bitte zwei Werte angeben. Ohne Einheit gilt die Normierung auf −1 bis 1.')
    if unit and family=='strength':
        parts=list(re.finditer(NUMBER,text))
        marker=re.search(r'(?:grad|rad(?:iant)?|pi)\b|°|π',text,re.I)
        if len(tokens)!=1 or not marker or not parts[0].end()<=marker.start()<parts[1].start():
            return ask('Nur der erste Wert ist ein Winkel. Bitte danach den Anteil angeben.')
    a,b=angles(extension,i,values,unit)
    value=point(extension,i,a,b,child)
    info=f'Winkel {a:.4g} π, '+(f'zweiter Winkel {b:.4g} π' if family=='angles' else f'Anteil {(1+b)/2:.4g}')
    if source=='Bell-Wert für Werner-Mischung':
        info+=' · Referenz S = 2 p (cos θ + sin θ), θ ist der erste Winkel.'
    if str(i) in extension['additional']:
        info+=' · Näherung aus PT11BB.'
        if not 0<=value<=1:
            return ask(f'Die Näherung {value:.7g} liegt außerhalb von 0 bis 1. Bitte den Grenzfall nachprüfen.')
    return result(value,source,info)
