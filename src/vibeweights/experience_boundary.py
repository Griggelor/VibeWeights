"""Shared immutable experience boundary for evolutionary evidence."""
import json
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash
from . import social_revisions

def experience_boundary(cooperation,session,episode,*,scope):
    identifier(session);identifier(episode)
    raw=cooperation.db.execute(
        'SELECT rowid,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',
        (session,episode)).fetchone()
    if raw is None:raise ContractError(scope+' boundary missing')
    try:
        rowid,spec_sha,receipt_raw,sha=raw;r=json.loads(receipt_raw)
        if (_hash(r)!=sha or r['session']!=session or r['episode']!=episode
            or r['spec_sha256']!=spec_sha or r['contract']!='social-episodes-v1'):
            raise ContractError(scope+' boundary integrity')
        chain=social_revisions.history(cooperation.db,session)
        social_revisions.historical(chain,r)
        return rowid,{'episode':episode,'receipt_sha256':sha}
    except ContractError:raise
    except (KeyError,ValueError,TypeError) as e:raise ContractError(scope+' boundary integrity') from e
