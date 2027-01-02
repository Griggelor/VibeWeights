"""Optional synthetic demo source. Never imported for prediction or manual learning."""


def example(name):
    if name not in ('doppelt','gemeinsam'):
        raise ValueError('unknown example')

    def teacher(x):
        a,b = x
        if name=='gemeinsam':
            return a*b-7*(a>=75 and b>=120)
        return a*b-4*(a>=75)+9*(b>=120)
    return teacher,lambda p,y: teacher(p)==y
