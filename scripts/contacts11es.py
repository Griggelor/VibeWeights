"""Synthetic contact logger. No model, reports, annotations or EM imports."""
import json


def contacts():
    # Physical sockets, in acquisition order. Each initiates two exchanges
    # with a different peer. Return pulses travel in the opposite direction.
    for slot, (port, peer) in enumerate(((0, 2), (0, 1), (1, 2), (1, 0), (2, 1), (2, 0))):
        for pulse, sender, receiver in ((1, port, peer), (2, peer, port)):
            # An independently miswired instrument exchanges the initiating
            # socket and the idle socket. The contact matrix is unchanged.
            wiring = list(range(3))
            idle = 3 - port - peer
            wiring[port], wiring[idle] = idle, port
            yield [slot, pulse, sender, receiver, wiring[sender], wiring[receiver]]


if __name__ == '__main__':
    print(json.dumps(list(contacts())))
