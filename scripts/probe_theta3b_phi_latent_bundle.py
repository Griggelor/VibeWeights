"""dev379: portable normalized adapter latent-only bundle, isolated restore and native use."""
import argparse
import os
import shutil
import importlib.util
from pathlib import Path
import probe_theta3b_phi_reconstruction as old
import probe_theta3b_phi_scale_normalization as norm
import probe_phi_normalized_native_confirmation as native
abi=old.abi
ref=old.ref
discovery=old.discovery
size=old.size
require=old.require
CONTRACT='dev379-theta3b-phi-latent-bundle-v1'
THETA_STATE='ffa03ea0f26c4b53bb14e751447780a4bf43ed5d30641f7b4498c4068f3adc2c'
EXPECTED={
 'a':('7c48434fc4c164b0cbc20fbe42371d819e660cdfe0811948123261bd647756e2','6488809d88e4cd2a9861de147ad01908b6c7a609ad1839ae38b21f0bf04d9a4b','00d9845871e3af2fbd8cc2b060c592d446589dd62026d5a34208ce31c5dd9701'),
 'a-control':('ba9098b2f1be2d7f628aec9da24ef75f75807805c69a55caf7623a141320f2b5','ada65c9a693d938493d8c859ecc0fd5ac5be30c194ba7a03abb3e22c793611bf','22e1f5753b2eaf1c4fb930a63e2d7eb6df905ebae32572311389040aa7993962'),
 'b':('71368aec60645fe4fb5b0f7e7ed6f1859bfc1de881225bee1a0153225347d06d','156ede2085abef4ce5ffec52620ed88236d62d46c917c1c1c207ee0ba75131bc','234181be498726fabf9e2e7f6a3c5c13e2ec54d26cbca53b814baea03df8027f'),
 'b-control':('9c0418a8a2c2a7195312061b4b0cded10412b8ab9eeb46c16cf1bb9a7f9e2fae','806ea892719eed4efb9aa4771006d5e300f912380036ed0f894f8521234373b9','17b15e069432cacd6efc39810ce5a9411a0fbd8714eed01e1f7380fceecfbdbe')}
FILES=('normalized-latents.safetensors','scales.json','custom-lape.safetensors')
SEEDS=(37901,37902)

def pins(arm):
    return {k:native.PINS[arm][k] for k in FILES[:2]}|{FILES[2]:old.LAPE_PINS[FILES[2]]}

def manifest_contract(m,arm):
    require(m['contract']==CONTRACT and m['arm']==arm and m['files']==pins(arm)
        and m['source_state_sha256']==EXPECTED[arm][0] and m['latent_state_sha256']==EXPECTED[arm][1]
        and m['expected_restored_state_sha256']==EXPECTED[arm][2]
        and m['theta_state_sha256']==THETA_STATE and m['theta_revision']==size.specification('3B')['revision']
        and m['native_order']==list(abi.ORDER) and m['window_rows']==list(abi.ROWS)
        and m['source_report_sha256']==native.PINS[arm]['report.json']
        and m['source_cold_sha256']==native.PINS[arm]['cold.json']
        and m['original_trained_values_present'] is False and m['reconstructed_weights_present'] is False
        and m['admission'] is False and m['original_rule_gate_pass'] is False,
        'exact latent bundle manifest')

def load_bundle(folder,arm):
    import torch,math
    from safetensors.torch import load_file
    require(set(p.name for p in folder.iterdir())==set(FILES)|{'manifest.json'},'latent-only bundle member set')
    m=discovery.read(folder/'manifest.json');manifest_contract(m,arm)
    require(all(discovery.sha(folder/k)==v for k,v in pins(arm).items()),'exact latent-only file bytes')
    z=load_file(str(folder/FILES[0]))
    require(set(z)=={f'window_{i:03d}' for i in range(3)} and all(t.shape==(2048,128)
        and t.dtype==torch.bfloat16 and bool(torch.isfinite(t).all()) for t in z.values())
        and ref.state_digest(z)==EXPECTED[arm][1],'native full latent ABI')
    s=discovery.read(folder/FILES[1])
    require(s['contract']==norm.CONTRACT and s['source_state_sha256']==EXPECTED[arm][0]
        and s['order']==list(abi.ORDER) and set(s['normalized'])==set(abi.ORDER)
        and all(type(v) is float and math.isfinite(v) and v>0 for v in s['normalized'].values()),'exact scale metadata')
    lape=load_file(str(folder/FILES[2]))
    require(set(lape)==set(abi.ORDER) and all(t.shape==(512,) and t.dtype==torch.float32
        and bool(torch.isfinite(t).all()) for t in lape.values()),'actual custom LAPE ABI')
    require(m['payload_bytes']==sum((folder/k).stat().st_size for k in FILES),'exact bundle payload size')
    return m,z,s['normalized'],lape

def pack(full,codec,lape,arm,out):
    r,c=old.pinned_report(full,native.PINS[arm])
    require(set(p.name for p in full.iterdir())==set(native.PINS[arm]) and
        all(discovery.sha(full/n)==h for n,h in native.PINS[arm].items()),'exact original full artifact')
    require(r['contract']==norm.CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and r['source_state_sha256']==EXPECTED[arm][0] and r['theta_state_sha256']==THETA_STATE
        and r['result']['normalized']['latent_state_sha256']==EXPECTED[arm][1]
        and r['result']['normalized']['reconstructed_state_sha256']==EXPECTED[arm][2]
        and not r['diagnostic_gates']['normalized_relative_l2_at_most_half']
        and not r['source_rule_gate_pass'] and not r['admission'],'exact technical source, failed functional gate preserved')
    cr,cc=old.pinned_report(codec,old.CODEC_PINS)
    lr,lc=old.pinned_report(lape,old.LAPE_PINS)
    require(cr['contract']==abi.CONTRACT and cr['result'][arm+'.safetensors']['state_sha256']==EXPECTED[arm][0]
        and tuple(cr['native_order'])==abi.ORDER and tuple(cr['window_rows'])==abi.ROWS,'exact raw ABI provenance')
    require(lr['contract']=='dev369-phi-preconditioned-custom-lape-v1' and lr['generated_candidates']==7
        and lr['custom_lape_generated'] and not lr['admission'] and lc['warmup_exact'],'exact custom LAPE provenance')
    out.mkdir(parents=True,exist_ok=False)
    for k in FILES:shutil.copyfile((lape if k==FILES[2] else full)/k,out/k)
    m=dict(contract=CONTRACT,arm=arm,files=pins(arm),source_state_sha256=EXPECTED[arm][0],
        latent_state_sha256=EXPECTED[arm][1],expected_restored_state_sha256=EXPECTED[arm][2],
        theta_state_sha256=THETA_STATE,theta_revision=r['theta_revision'],
        native_order=list(abi.ORDER),window_rows=list(abi.ROWS),
        structure=cr['result'][arm+'.safetensors']['structure'],
        window_signal_sha256=r['result']['normalized']['window_signal_sha256'],
        source_report_sha256=native.PINS[arm]['report.json'],source_cold_sha256=native.PINS[arm]['cold.json'],
        payload_bytes=sum((out/k).stat().st_size for k in FILES),raw_fp32_value_bytes=abi.TOTAL*4,
        original_trained_values_present=False,reconstructed_weights_present=False,
        original_rule_gate_pass=False,admission=False)
    discovery.dump(out/'manifest.json',m)
    load_bundle(out,arm)

def readout(state):
    import torch
    m=old.native_model(state);out=[]
    with torch.inference_mode():
        for seed in SEEDS:
            rng=torch.Generator().manual_seed(seed)
            for n in (1,8,32):
                x=torch.randn(2,n,3072,generator=rng)
                y=torch.randn(2,n,3072,generator=rng)
                v=m(x,y)
                require(bool(torch.isfinite(v).all()),'finite adapter function')
                out.append(dict(seed=seed,length=n,source_sha256=ref.vector_digest(x),
                    target_sha256=ref.vector_digest(y),delta_sha256=ref.vector_digest(v),delta_norm=float(v.double().norm())))
    require(ref.state_digest(m.state_dict())==ref.state_digest(state),'frozen native material')
    return out

def restore(snapshot,bundle,arm,out,cold):
    import torch
    from theta.pipeline_weight_space import EncodedModel
    from safetensors.torch import save_file,load_file
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(379);torch.use_deterministic_algorithms(True)
    m,z,scales,signals=load_bundle(bundle,arm)
    spec=size.specification('3B');snap=discovery.read(snapshot)
    require(snap['variant']=='3B' and snap['revision']==spec['revision'],'pinned 3B snapshot')
    pipe=size.load(Path(snap['path']),spec,'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    require(before==THETA_STATE,'same exact frozen Theta state')
    template=abi.template(.375 if cold else 0.)
    h=old.checked_windows(pipe,template,signals,m,False)
    require(h==m['window_signal_sha256'],'exact layout and actual LAPE signal binding')
    raw=pipe.decode(EncodedModel(latents=[z[f'window_{i:03d}'] for i in range(3)],state_dict=template),
        lape=signals,batch_size=1).state_dict
    abi.check_order(raw);state=norm.transform(abi.canonical(raw),scales,inverse=True)
    state_hash=ref.state_digest(state);file=out/'restored.safetensors'
    exact=state_hash==EXPECTED[arm][2]
    if not cold:save_file({k:t.contiguous().clone() for k,t in state.items()},str(file))
    else:require(ref.state_digest(load_file(str(file)))==state_hash,'exact cold restored material')
    require(ref.state_digest(pipe.model.state_dict())==before,'frozen Theta')
    total=m['payload_bytes']+(bundle/'manifest.json').stat().st_size
    report=dict(contract=CONTRACT,status='COMPLETED' if exact else 'RESTORE_MISMATCH',arm=arm,
        manifest_sha256=discovery.sha(bundle/'manifest.json'),bundle_file_sha256=m['files'],
        payload_bytes=m['payload_bytes'],bundle_bytes=total,raw_fp32_value_bytes=m['raw_fp32_value_bytes'],
        theta_revision=spec['revision'],theta_state_sha256=before,torch=torch.__version__,precision='bf16',
        expected_state_sha256=EXPECTED[arm][2],restored_state_sha256=state_hash,
        restored_file_sha256=discovery.sha(file),matches_historical_candidate=exact,readout=readout(state),
        original_source_weights_supplied=False,encoder_executed=False,source_rule_gate_pass=False,
        training_steps=0,semantic_gain_pass=False,assimilation_pass=False,admission=False)
    if not cold:discovery.dump(out/'report.json',report)
    else:
        same=discovery.read(out/'report.json')==report
        discovery.dump(out/'cold.json',dict(cold_exact=same,actual=report,training_steps=0,
            report_sha256=discovery.sha(out/'report.json'),zero_vs_sentinel_schema_only=True))
        require(same,'exact source-free cold')
    require(exact,'historical normalized candidate mismatch')

def native_only(restored,arm,out):
    import torch
    from safetensors.torch import load_file
    require(importlib.util.find_spec('theta') is None,'separate native-only environment without Theta')
    require(set(p.name for p in restored.iterdir())=={'report.json','cold.json','restored.safetensors'},'native-only material')
    r=discovery.read(restored/'report.json');c=discovery.read(restored/'cold.json')
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and r['matches_historical_candidate'] and r['restored_state_sha256']==EXPECTED[arm][2]
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==discovery.sha(restored/'report.json')
        and discovery.sha(restored/'restored.safetensors')==r['restored_file_sha256'],'exact restored artifact')
    torch.set_num_threads(2);torch.manual_seed(379);torch.use_deterministic_algorithms(True)
    state=abi.canonical(load_file(str(restored/'restored.safetensors')))
    require(ref.state_digest(state)==EXPECTED[arm][2],'exact native-only restored state')
    actual=readout(state);exact=actual==r['readout']
    out.mkdir(parents=True,exist_ok=False)
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,
        restored_state_sha256=EXPECTED[arm][2],restored_report_sha256=discovery.sha(restored/'report.json'),
        native_only_exact=exact,readout=actual,theta_installed=False,source_weights_supplied=False,
        training_steps=0,semantic_gain_pass=False,assimilation_pass=False,admission=False))
    require(exact,'exact native-only adapter replay')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('pack','restore','cold','native'))
    for k in ('snapshot-file','full','codec','lape','bundle','restored','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--arm',required=True,choices=old.ARMS)
    a=p.parse_args()
    require(a.output is not None,'explicit output')
    if a.phase=='pack':
        require(all(v is not None for v in (a.full,a.codec,a.lape)),'exact pack dependencies')
        pack(a.full,a.codec,a.lape,a.arm,a.output)
    elif a.phase=='native':
        require(a.restored is not None,'restored material only')
        native_only(a.restored,a.arm,a.output)
    else:
        require(a.snapshot_file is not None and a.bundle is not None,'latent bundle and Theta snapshot only')
        if a.phase=='restore':a.output.mkdir(parents=True,exist_ok=False)
        restore(a.snapshot_file,a.bundle,a.arm,a.output,a.phase=='cold')
if __name__=='__main__':main()
