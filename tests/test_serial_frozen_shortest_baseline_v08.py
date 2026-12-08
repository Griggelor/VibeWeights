from vibeweights.serial_frozen_shortest_baseline import classify,activation

def test_zero_interface_is_not_intrinsic_deficit():
    r={"actual":{"native_forwards":0,"owner_steps":1},"self_activated":[],
       "attempts":[{"candidate":0.,"verified":False}]}
    out=classify([r])
    assert out["outcome"]=="NO_EXPOSED_INTERFACE"
    assert out["intrinsic_weight_deficit_established"] is False
    r["actual"]["native_forwards"]=1
    assert classify([r])["outcome"]=="EXPOSED_INTERFACE_MEASURED"

def test_neutral_activation_no_owner_preference():
    h={(o,""):(tuple([1.]*17+[0.]+[1.]*14),0,"","") for o in ("a","b")}
    assert activation(h,["a","b"],[0.]*17+[1.]+[0.]*14)=={"a":0.,"b":0.}
