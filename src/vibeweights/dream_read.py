"""One private binary concept on six inputs. No dependencies or training state."""


def predict(mask, x):
    if type(mask) is not int or not 0 <= mask < 1 << 64:
        raise ValueError('invalid prediction mask')
    if type(x) is not str or len(x) != 6 or set(x) - {'0', '1'}:
        raise ValueError('expected six binary digits')
    return (mask >> int(x, 2)) & 1
