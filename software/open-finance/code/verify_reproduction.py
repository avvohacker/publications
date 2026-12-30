"""Verify historical numerical results and replication standard errors."""
import json
import math
from pathlib import Path
import sys
import numpy as np
from advice_model import avg, simulate

ROOT = Path(__file__).resolve().parents[1]
ref = json.loads((ROOT / 'results.json').read_text(encoding='utf-8'))
cache = {}
checks = []
loss_se = []
share_se = []
se_scenarios = set()


def run(**kw):
    key = tuple(sorted(kw.items()))
    if key not in cache:
        cache[key] = avg(n_seeds=20, n_cust=50_000, **kw)
    return cache[key]


def check(label, actual, expected):
    checks.append((label, float(actual), float(expected)))


def reported(label, quantities, **kw):
    se_scenarios.add(tuple(sorted(kw.items())))
    outcome = run(**kw)
    for key in quantities:
        mean, se = outcome[key]
        dest = share_se if key.startswith('share') else loss_se
        mult = 100 if dest is share_se else 1
        dest.append((float(se * mult), label, key, kw, float(mean * mult)))


for a0, row in ref['fig2'].items():
    for i, sigma in enumerate(row['sigma']):
        kw = dict(alpha=float(a0), sigma=sigma)
        result = run(**kw)
        check('fig2 total '+a0+' '+str(sigma), result['loss_total'][0], row['total'][i])
        check('fig2 conflict '+a0+' '+str(sigma), result['loss_conflict'][0], row['conflict'][i])
        reported('Figure 2', ('loss_total', 'loss_conflict'), **kw)

for i, lam in enumerate(ref['fig3']['lam']):
    for name, firewall in [('no_fw', False), ('fw', True)]:
        kw = dict(alpha=.5, sigma=.5, lam=lam, firewall=firewall)
        result = run(**kw)
        for key, metric in [('share', 'share_in_house'), ('loss', 'loss_total')]:
            check('fig3 '+key+' '+name+' '+str(lam), result[metric][0], ref['fig3'][name][key][i])
        reported('Figure 3', ('loss_total', 'share_in_house'), **kw)

base = dict(alpha=.25, sigma=.5, lam=1.0)
regimes = [{}, dict(firewall=True), dict(regime='comparison'),
           dict(review_d=.8, auto_bias=0), dict(review_d=.8, auto_bias=.5),
           dict(review_d=.8, auto_bias=.9),
           dict(firewall=True, regime='comparison', review_d=.8, auto_bias=.5)]
for i, variant in enumerate(regimes):
    kw = {**base, **variant}
    result = run(**kw)
    for key, metric, index in [('loss', 'loss_total', 0), ('se', 'loss_total', 1), ('share_in_house', 'share_in_house', 0)]:
        check('fig4 '+key+' '+str(i), result[metric][index], ref['fig4'][key][i])
    reported('Figure 4', ('loss_total', 'share_in_house'), **kw)
check('benchmark', run(alpha=1., sigma=.5)['loss_total'][0], ref['fig4']['aligned_benchmark'])
reported('Figure 4 aligned benchmark', ('loss_total',), alpha=1., sigma=.5)

for label, extra in [('Baseline', {}),
                     ('No inducements on external products', dict(inducements=False)),
                     ('Larger product universe (8 in-house, 24 external)', dict(n_in=8, n_ext=24)),
                     ('Stricter suitability floor (v_floor = 0)', dict(v_floor=0.))]:
    row = ref['robust'][label]
    for alpha in (.5, .25):
        lo_kw = dict(alpha=alpha, sigma=2., **extra)
        hi_kw = dict(alpha=alpha, sigma=.1, **extra)
        lo, hi = run(**lo_kw), run(**hi_kw)
        for key, actual in [('total_low',lo['loss_total'][0]),
                            ('total_high',hi['loss_total'][0]),
                            ('conflict',hi['loss_conflict'][0])]:
            check('robust '+label+' '+str(alpha)+' '+key, actual, row[f'a{alpha}'][key])
        reported('Table 3 '+label, ('loss_total',), **lo_kw)
        reported('Table 3 '+label, ('loss_total','loss_conflict'), **hi_kw)
    for i, lam in enumerate((0,1,2)):
        kw = dict(alpha=.5, sigma=.5, lam=lam, **extra)
        check('robust lambda '+label+' '+str(lam), run(**kw)['loss_conflict'][0], row['lam'][i])
        reported('Table 3 '+label, ('loss_conflict',), **kw)
    kw = dict(alpha=0., sigma=.5, lam=2, regime='comparison', **extra)
    check('robust comparison '+label, run(**kw)['loss_conflict'][0], row['cmp'])
    reported('Table 3 '+label, ('loss_conflict',), **kw)

for a0, row in ref['welfare'].items():
    lo = run(alpha=float(a0), sigma=2.)
    hi = run(alpha=float(a0), sigma=.1)
    for key, actual in [('w_low',lo['welfare'][0]), ('w_high',hi['welfare'][0]),
                        ('m_low',lo['margin'][0]), ('m_high',hi['margin'][0]),
                        ('conflict',hi['loss_conflict'][0]),
                        ('unsuit_low',lo['share_unsuitable'][0]),
                        ('unsuit_high',hi['share_unsuitable'][0])]:
        check('welfare '+a0+' '+key, actual, row[key])

for sigma in (2., .1):
    reported('Text: unsuitable share', ('share_unsuitable',), alpha=.25, sigma=sigma)

fails = [(name, x, y) for name, x, y in checks
         if not math.isclose(x, y, abs_tol=1e-10, rel_tol=1e-10)]
print('NumPy:', np.__version__)
print('Historical comparisons:', len(checks), 'scenarios:', len(cache))
print('Exact matches:', sum(x == y for _, x, y in checks))
print('Maximum absolute difference:', max(abs(x-y) for _,x,y in checks))
print('Failures:', fails)
print('SE scenarios:', len(se_scenarios))
for name, values in [('loss',loss_se), ('share',share_se)]:
    se, label, key, kw, mean = max(values, key=lambda x:x[0])
    print(name, 'reported values:', len(values))
    print(name, 'max SE (historical ddof=0):', se, 'percentage points')
    print(name, 'max SE (sample ddof=1):', se * math.sqrt(20/19), 'percentage points')
    print('  ', label, key, kw, 'mean:', mean)

# Ratio-of-means shares are checked separately via the first-order delta method.
# Their SE is not part of the archived avg() outputs.
for sigma in (2., .05):
    samples = [simulate(alpha=.25, sigma=sigma, seed=i) for i in range(20)]
    x = np.array([s['loss_conflict'] for s in samples])
    y = np.array([s['loss_total'] for s in samples])
    ratio = x.mean()/y.mean()
    delta = (x-ratio*y)/y.mean()
    print('Derived conflict fraction, sigma=', sigma, 'mean=',ratio*100,
          'SE (ddof=0)=', delta.std(ddof=0)/math.sqrt(20)*100,
          'SE (ddof=1)=', delta.std(ddof=1)/math.sqrt(20)*100)

sys.exit(bool(fails or len(checks) != 197 or len(cache) != 91 or len(se_scenarios) != 87))
