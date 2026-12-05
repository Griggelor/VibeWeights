from vibeweights.serial_reactivation_evidence import score,ARMS


def rows(*,recover=True,pair=True,normal_loss=False,stress_loss=False):
    out=[]
    for i in range(16):
        def arm(ok,owner_pair=False,work=4):
            return {"correct":ok,"released":[1.] if ok else None,"owner_pair":owner_pair,
                "native_forwards":work,"owner_steps":work}
        x=dict(zip(ARMS,[arm(True),arm(not normal_loss,work=8),arm(i>=8),
            arm((recover or i>=8) and not (stress_loss and i>=8),pair,work=8)]))
        out.append({"family":"f"+str(i//4),"arms":x})
    return out


def test_conditional_gain_is_not_authorization():
    a=score(rows())
    assert a["conditional_resilience_pass"] and a["total"]["recoveries"]==8
    assert a["total"]["normal_extra_forwards"]==64 and not a["reactivation_authorized"]


def test_no_gain_or_no_real_pair_or_retention_loss_blocks():
    for opts in ({"recover":False},{"pair":False},{"normal_loss":True},{"stress_loss":True}):
        assert not score(rows(**opts))["conditional_resilience_pass"]
    assert not score(rows()[:4])["conditional_resilience_pass"]
