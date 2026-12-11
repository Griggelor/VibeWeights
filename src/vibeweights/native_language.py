"""Full frozen language participant at the existing numerical Environment boundary.

Token IDs are numerical transport, not a shared semantic latent ABI. The
trusted host supplies a bounded generator; this adapter never validates its
own output or interprets a task's semantics. No model download or training.
"""
from itertools import islice
from .abi import ContractError
from .environment import Signal, identifier


class NativeLanguageExpert:
    """One explicit token request, one proposal, no autonomous publication."""
    def __init__(self, expert_id, generator, *, vocab_size, input_limit=1024,
                 output_limit=64, scope='global', request='language:tokens',
                 response='language:proposal'):
        self.id = identifier(expert_id)
        self.scope = identifier(scope)
        self.request = identifier(request)
        self.response = identifier(response)
        if (self.request == self.response or not callable(generator)
                or type(vocab_size) is not int or not 1 <= vocab_size <= 2**31
                or type(input_limit) is not int or not 1 <= input_limit <= 4096
                or type(output_limit) is not int or not 1 <= output_limit <= 4096):
            raise ContractError('native language contract')
        self.generator = generator
        self.vocab_size = vocab_size
        self.input_limit = input_limit
        self.output_limit = output_limit

    def _tokens(self, values, limit):
        if (type(values) is not tuple or not 1 <= len(values) <= limit
                or any(type(t) is not int or not 0 <= t < self.vocab_size for t in values)):
            raise ContractError('native language token bounds')
        return values

    def _request(self, snapshot):
        matches = [s for s in snapshot if (s.scope,s.topic)==(self.scope,self.request)]
        if len(matches) > 1:
            raise ContractError('duplicate native language request')
        return matches[0] if matches else None

    def relevant(self, snapshot):
        return self._request(snapshot) is not None and not any(
            (s.scope,s.topic)==(self.scope,self.response) for s in snapshot)

    def forward(self, snapshot):
        request = self._request(snapshot)
        if request is None:
            raise ContractError('native language request missing')
        tokens = self._tokens(request.values,self.input_limit)
        generated = tuple(islice(self.generator(tokens,self.output_limit),self.output_limit+1))
        generated = self._tokens(generated,self.output_limit)
        return (Signal(self.scope,self.response,generated),)
