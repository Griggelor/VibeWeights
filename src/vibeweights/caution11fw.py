"""Re-evaluate an FS posterior with an additional cost for a bad release."""


def decisions(estimate, offer, reply):
    standard = estimate.margin(reply)
    wrong = 1 - estimate.p
    if reply is True:
        wrong *= estimate.false_alarm
    elif reply is False:
        wrong *= 1 - estimate.false_alarm
    strict = standard >= 2 * wrong
    conflict = set(offer.votes) == {True, False}
    return strict, strict if conflict else standard >= 0
