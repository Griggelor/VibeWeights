"""Frozen teaching stream. Neither instructions nor task indices go to the learner."""
from hashlib import sha256

NUM = [(str(a),str(b)) for a,b in [(2,3),(5,2),(4,7),(9,3),(6,4),(3,8),
                                   (8,5),(7,1),(3,6),(2,9),(5,7),(8,2)]]
TEXT = [('rain','sky'),('sun','light'),('leaf','trees'),('note','paper'),('blue','jay'),
        ('doors','bell'),('map','stone'),('chair','wood'),('sandy','hill'),('air','plane'),
        ('moon','stars'),('cup','board')]
LESSONS = [
    ('Add the two numbers.', '7','8'),
    ('Multiply the two numbers.', '12','12'),
    ('Find the perimeter of a rectangle with these two side lengths.', '14','16'),
    ('Convert hours and minutes to total minutes.', '184','362'),
    ('Square the first number and add the second.', '13','38'),
    ('Tickets cost 3 dollars per adult and 2 per child. Find the total for adults, children.', '17','22'),
    ('Each group has b children and one adult. Find the total people for a groups, b children each.', '15','18'),
    ('Return the larger number.', '4','6'),
    ('Join the words without a space.', 'redbird','tabletop'),
    ('Join the words in opposite order without a space.', 'birdred','toptable'),
    ('Return the two initials together in lowercase.', 'rb','tt'),
    ('Join the first two letters of the first word and last two of the second word.', 'rerd','taop'),
    ('Reverse the letters of the first word. Ignore the second.', 'der','elbat'),
    ('Return the longer word. If tied, return the first.', 'bird','table')
]


def pool(i):
    return NUM if i<8 else TEXT


def prompts():
    for i,(task,y,z) in enumerate(LESSONS):
        a,b = ('3,4','6,2') if i<8 else ('red,bird','table,top')
        for x in pool(i):
            yield f"{task} Answer only.\n{a} -> {y}\n{b} -> {z}\n{','.join(x)} ->"


def signature():
    return sha256('\n'.join(prompts()).encode()).hexdigest()
