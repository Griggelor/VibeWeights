"""Optional synthetic environment. The student receives only values and verdicts."""


def promotion(period):
    if type(period) is not int or not 33<=period<=4096:
        raise ValueError('outside demo')
    def lessons(x):
        a,b = x
        return (a-a//period)*b
    return lessons,lambda x,y:lessons(x)==y
