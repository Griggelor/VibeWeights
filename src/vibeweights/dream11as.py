"""Compress many detached specialists into a learned low-rank transition code."""
import numpy as np
from .experience11as import softmax


def twostep(p):
    # [world, first operator, second operator, start, end]
    return np.einsum('naij,nbjk->nabik', p, p)


def reverse(p, g):
    return (np.einsum('nabik,nbjk->naij', g, p)
            + np.einsum('nabik,naij->nbjk', g, p))


class Pool:
    """One expandable latent per world, coupled only through the shared decoder."""
    def __init__(self, seed, rank=12):
        self.rng = np.random.default_rng(seed)
        self.decoder = self.rng.normal(0., .16, (rank, 32))
        self.latent = np.empty((0, rank))

    def expand(self, count):
        extra = self.rng.normal(0., .16, (count, len(self.decoder)))
        self.latent = np.vstack((self.latent, extra))

    def save(self):
        return dict(decoder=self.decoder.tolist(), latent=self.latent.tolist(),
                    rng=self.rng.bit_generator.state)

    @classmethod
    def load(cls, d):
        net = cls(0)
        net.decoder, net.latent = np.array(d['decoder']), np.array(d['latent'])
        net.rng.bit_generator.state = d['rng']
        return net

    def weights(self):
        return (self.latent@self.decoder).reshape(-1, 8, 4)

    def practice(self, start, source, steps, mode):
        stop = start + len(source)
        known = source.max(-1) >= .9
        if mode in ('dream', 'swap'):
            # No real labels enter the dream. Keep only confident predictions.
            synthetic = twostep(source)
            if mode == 'swap':
                synthetic = np.roll(synthetic, 1, axis=0)
            valid = synthetic.max(-1) >= .9
        elif mode == 'replay':
            observed = np.eye(4)[source.argmax(-1)]
        else:
            raise ValueError('unknown teacher')
        m = [np.zeros_like(self.latent[start:stop]), np.zeros_like(self.decoder)]
        v = [np.zeros_like(t) for t in m]
        counts = []
        for step in range(1, steps+1):
            z = self.latent[start:stop]
            p = softmax((z@self.decoder).reshape(-1, 2, 4, 4))
            if mode == 'replay':
                grad = (p-observed)*known[..., None]
                counts.append(int(known.sum()))
            else:
                q = twostep(p)
                # Select eight largest disagreements per world before this update.
                surprise = np.where(valid, ((q-synthetic)**2).sum(-1), -1.)
                ranks = np.argsort(np.argsort(-surprise.reshape(len(q), -1), kind='stable'), axis=1)
                mask = valid & (ranks.reshape(valid.shape) < 8)
                g = reverse(p, -(synthetic/np.maximum(q, 1.e-12))*mask[..., None])
                grad = p*(g-(g*p).sum(-1, keepdims=True))
                counts.append(int(mask.sum()))
            delta = grad.reshape(-1, 32)
            grads = (delta@self.decoder.T, z.T@delta)
            for i, (x, dx) in enumerate(zip((z, self.decoder), grads)):
                m[i] = .9*m[i]+.1*dx
                v[i] = .999*v[i]+.001*dx**2
                x -= .035*(m[i]/(1-.9**step))/(np.sqrt(v[i]/(1-.999**step))+1.e-8)
        return sum(counts)
