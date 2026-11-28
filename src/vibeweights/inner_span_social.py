"""Admitted inner spans participate as ordinary local experts on the reference ABI."""
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash
from .fragment_social_ports import unpack_tokens
from .inner_span_task import InnerSpanCompetence


class InnerSpanPortCore:
    """No topic-matching gate, rank or memoized prediction.

    The port is a compatibility property of this reference ABI, derived from
    the immutable usage evidence, not an externally assigned head target.
    """
    def __init__(self,id,competence):
        if not isinstance(competence,InnerSpanCompetence):
            raise ContractError('admitted inner span required')
        competence.assert_live()
        self.id=identifier(id);self._expert=competence
        self.port=competence.m['usage_evidence']['port']
        self.scale=(1.,.25)[self.port]
        self.output_width=2
        self.artifact_sha256=self._identity()

    def _identity(self):
        return _hash({'contract':'inner-span-port-v1','manifest':self._expert.m,
                      'port':self.port,'scale':self.scale})

    def assert_live(self):
        if (self._identity()!=self.artifact_sha256
            or self.port!=self._expert.m['usage_evidence']['port']
            or self.scale!=(1.,.25)[self.port]):
            raise ContractError('social inner span changed')
        self._expert.assert_live()

    def assert_admission(self,cooperation):
        if self._expert.store is not cooperation:
            raise ContractError('social inner span requires same evidence store')
        self.assert_live()

    def contribute(self,payload):
        self.assert_live()
        tokens=unpack_tokens(payload)[self.port]
        bit=self._expert.predict(tokens)
        if type(bit) is not int or bit not in (0,1):raise ContractError('social inner span bit')
        output=[0.,0.];output[self.port]=self.scale*(2*bit-1)
        return tuple(output)
