"""PT11CI. A local, opt-in question protocol. Neither model loader nor answer key."""
from hashlib import sha256
import json
import re


def prompts():
    result = []
    for left, right in [('Ava', 'Bex'), ('Zim', 'Tor'), ('Kip', 'Sol'), ('Ula', 'Din')]:
        for src, dst in ((left, right), (right, left)):
            for status in ('off', 'on'):
                result.append(
                    f"Two lamps {left} and {right} are each either on or off. "
                    f"The only rule is: if {left} is on, then {right} is on. "
                    f"{src} is {status}. Is {dst} on? "
                    "Return exactly one word: YES if necessarily on, NO if necessarily off, "
                    "or UNKNOWN if either state is possible.")
    return result


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return sha256(raw.encode()).hexdigest()


def pack(fingerprint, replies):
    if not isinstance(fingerprint, str) or not re.fullmatch('[a-f0-9]{64}', fingerprint):
        raise ValueError('invalid donor fingerprint')
    rows = []
    for i, (prompt, (reply, stop)) in enumerate(zip(prompts(), replies, strict=True)):
        if not isinstance(reply, str) or len(reply) > 4096 or stop not in ('eos', 'max_tokens'):
            raise ValueError('invalid generation record')
        reply.encode('utf-8')
        rows.append(dict(id=i, prompt_sha256=sha256(prompt.encode()).hexdigest(),
                         reply=reply, stop_reason=stop))
    data = dict(schema='vibeweights/11ci/1', fingerprint=fingerprint, rows=rows)
    return dict(data, sha256=digest(data))


def unpack(data):
    try:
        replies = [(row['reply'], row['stop_reason']) for row in data['rows']]
        expected = pack(data['fingerprint'], replies)
    except (TypeError, KeyError) as err:
        raise ValueError('invalid trace structure') from err
    if digest(data) != digest(expected):
        raise ValueError('trace mismatch (version, order, prompts, lengths or digest)')
    return replies


def read_trace(path):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError('duplicate key')
        return obj

    with path.open('rb') as f:
        raw = f.read(512001)
    if len(raw) > 512000:
        raise ValueError('oversize trace')
    data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    unpack(data)
    return data


def consensus(data):
    """Candidate labels in direction-major, truth-minor order. No partial votes."""
    replies = unpack(data)
    labels = {'NO': -1, 'UNKNOWN': 0, 'YES': 1}
    votes = [labels.get(text.strip()) if stop == 'eos' else None for text, stop in replies]
    cells = [votes[i::4] for i in range(4)]
    return [v[0] if len(set(v)) == 1 else None for v in cells], {
        'invalid': votes.count(None),
        'truncated': sum(reason == 'max_tokens' for _, reason in replies),
        'disagreement': sum(len(set(v) - {None}) > 1 for v in cells)}
