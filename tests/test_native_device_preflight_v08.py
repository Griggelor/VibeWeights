import pytest
import torch
from vibeweights import device_preflight as m


def test_cpu_operator_preflight():
    report=m.probe('cpu')
    assert report['status']=='PASS'
    assert set(report['checks'])=={'embedding_linear_fp32','causal_attention_fp32',
        'recurrent_conv_fp32','sparse_accumulation_fp64'}
    assert all(v['actual_device']=='cpu' and v['status']=='PASS' for v in report['checks'].values())


def test_no_gpu_fallback(monkeypatch):
    monkeypatch.setattr(torch.cuda,'is_available',lambda:False)
    with pytest.raises(RuntimeError,match='no CPU fallback'):m.probe('cuda:0')
    with pytest.raises(ValueError):m.probe('cpu:1')
    with pytest.raises(ValueError):m.probe('meta')


def test_operator_error_is_not_pass(monkeypatch):
    def fail(*args):raise RuntimeError('test unsupported operator')
    monkeypatch.setattr(m,'_recurrent',fail)
    report=m.probe('cpu')
    assert report['status']=='FAIL'
    assert report['checks']['recurrent_conv_fp32']['status']=='FAIL'
    assert report['checks']['causal_attention_fp32']['status']=='PASS'
