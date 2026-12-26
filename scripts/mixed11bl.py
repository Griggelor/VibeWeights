"""Count actual text answers until completion in four paired, synthetic populations."""
import json
import random
import time

from replay11bl import task
from study11bc import OUT, parent
from vibeweights.outcomes11bl import OutcomePolicy
from vibeweights.practice11bl import Practice
from vibeweights.questions11bc import Conversation, read_policy

ARMS = ('bc','discount','cumulative','split','switch_on_failure')
CONDITIONS = ('stable','change','noise','context')


class Switch(Practice):
    """Two-action control. Only the last request and observed closure guide the next choice."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.next_key = None

    def choose(self, options):
        self.pending_group = self.policy.context(options)
        if len(options) == 1:
            return self.pending_group[0]
        if self.next_key is None:
            self.next_key = self.rng.choice(self.pending_group)
        return self.next_key

    def execute(self, text):
        result = super().execute(text)
        if text.startswith('Angabe ') and result['kind']=='missing':
            self.next_key = result['field']
        return result


def episode(condition, family, seed, limit):
    stream = random.Random(93500+seed)
    for phase in range(2):
        positive = [True,False]*16
        stream.shuffle(positive)
        for nonzero in positive:
            x = stream.randint(1,limit)
            u = stream.random()
            invert = (phase if condition=='change' else
                      int(x>limit//2) if condition=='context' else 0)
            world = (seed%2) ^ invert ^ int(u >= (.5 if condition=='noise' else .8))
            text, facts, decisive = task(family,x,world)
            gold = 0
            if nonzero:
                decisive = None
                if family=='fahrt':
                    facts = {'tempo':'2 m/s','halt':'nie'}
                    gold = 2*x
                else:
                    facts = {'porto':'5 €','freigrenze':f'{x+1} €'}
                    gold = 5
            yield phase, text, facts, decisive, gold


def complete(agent, text, facts, decisive, gold):
    question = agent.execute(text)
    field = question['field']
    if question['kind']!='missing' or field not in facts:
        raise AssertionError('first question')
    result = agent.execute(f'Angabe {field} {facts[field]}')
    count = 1
    if field != decisive:
        other = result.get('field')
        if result['kind']!='missing' or other==field or other not in facts or 'value' in result:
            raise AssertionError('premature answer')
        result = agent.execute(f'Angabe {other} {facts[other]}')
        count += 1
    if (result['kind'] != 'result' or type(result.get('value')) not in (int,float)
            or result['value'] != gold or float(result['reply'].replace(',','.')) != gold):
        raise AssertionError('wrong answer')
    return count


def session(condition, family, seed, limit, anchor, reader, weights):
    params = (anchor,reader,weights)
    agents = {'bc':Conversation(None,*params)}
    for arm in ARMS[1:]:
        cls = Switch if arm=='switch_on_failure' else Practice
        agents[arm] = cls(*params, seed=94100+seed)
    agents['cumulative'].policy = OutcomePolicy(1.)
    groups = {k:OutcomePolicy(1.) for k in (False,True)}
    totals = {arm:[0,0] for arm in ARMS}
    positive = 0
    for i, (phase,text,facts,decisive,gold) in enumerate(episode(condition,family,seed,limit)):
        # Recover only the visible quantity. The split point is given to this control.
        x = int(text.split()[2])
        agents['split'].policy = groups[x>limit//2]
        positive += int(gold>0)
        for name, agent in agents.items():
            n = complete(agent,text,facts,decisive,gold)
            if (gold>0 and n!=2) or (name!='bc' and agent.updates != i+1):
                raise AssertionError('incorrect feedback accounting')
            totals[name][phase] += n
    if positive!=32:
        raise AssertionError('balance')
    return totals


def run():
    start = time.process_time()
    _, lesson, anchor = parent()
    weights = read_policy(OUT / 'policy.json',anchor)
    results = {}
    for condition in CONDITIONS:
        by_family = {}
        for family,limit in [('fahrt',20),('versand',98)]:
            by_family[family] = [session(condition,family,i,limit,anchor,lesson['reader'],weights)
                                 for i in range(16)]
        rows = [r for family in by_family.values() for r in family]
        sums = {arm:[sum(r[arm][i] for r in rows) for i in (0,1)] for arm in ARMS}
        results[condition] = dict(answers=sums,by_family=by_family)
    return dict(exploratory=True,per_condition_and_arm=dict(solved=2048,positive=1024,
                answers_positive=2048,wrong=0),results=results,cpu_s=round(time.process_time()-start,3))


if __name__ == '__main__':
    print(json.dumps(run(),allow_nan=False))
