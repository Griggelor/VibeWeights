"""Bounded question path over a live Application journal, for confirmed fictional rules."""
from .scoped_selection import select


def from_journal(app,question):
    from .knowledge06 import current_rule
    def lookup(world,subject):
        return current_rule(app,world=world,subject=subject,relation="rule")
    return select(question,lookup)


def respond(app,question,generate,record):
    """Call record before any answer. Only a scoped rule or an ordinary anchor reaches generate."""
    choice=from_journal(app,question)
    record(dict(choice))
    if choice["status"]=="selected":
        return generate(choice["rule"]+" "+question)
    if choice["status"]=="other":
        return generate(question)
    return "Unknown"
