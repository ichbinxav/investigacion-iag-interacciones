"""Recompute the token metrics and check calibration/evaluation alignment."""
import json
from pathlib import Path
import numpy as np

def verify():
    basis=None
    for p in list(Path('.').glob('*-result.json'))+list(Path('.').glob('output_*.json'))+list(Path('.').glob('hybrid_*.json')):
        variants=json.loads(p.read_text())
        for variant in variants.values():
            loss=np.array(variant.get('nll',variant.get('loss')))
            pred=np.array(variant['pred'])
            labels=np.array(variant['labels'])
            assert loss.shape==pred.shape==labels.shape==(240,)
            assert np.isfinite(loss).all()
            if basis is None:
                basis=labels
            np.testing.assert_array_equal(labels,basis)
            assert np.isclose(np.exp(loss[96:].mean()),variant.get('hold_ppl',variant.get('ppl')),rtol=1e-6)
            assert (pred[96:]==labels[96:]).sum()==variant['correct']
        print(p.name,len(variants))
    sensitivity=json.loads(Path('sensitivity.json').read_text())
    assert len(sensitivity)==28
    assert [s['layer'] for s in sensitivity]==list(range(28))
    assert {s['layer'] for s in sorted(sensitivity,key=lambda s:-s['local_cal'])[:5]}=={0,1,3,26,27}
    official=json.loads(Path('official_audit.json').read_text())
    assert {row['layer'] for row in official}=={0,26,27}
    assert max(row['relative_l2'] for row in official)<1e-5
    print('Verificado')
if __name__=='__main__':
    verify()
