"""
Stylised model of AI-supported advice under Open Finance.

Customer i chooses among J products: J_I in-house (institution's own balance-sheet
products) and J_E external (third-party products in an open-architecture offer).

    v_ij  = mu + eta_ij             true net value for the customer (risk-adjusted, after fees)
    m_j   = pi_j + lam * f_j        institutional margin for in-house products
    m_j   = c_j                     inducement for external products
    vhat  = v_ij + eps_ij           advisor's signal, eps ~ N(0, sigma^2); Open Finance lowers sigma
    E[v|vhat] = mu + k (vhat - mu)  with k = s_eta^2 / (s_eta^2 + sigma^2)

Advisor recommends j* = argmax_{j in S} alpha * E[v_ij|vhat] + (1 - alpha) * m_j,
where S is the admissible set defined by the governance regime:
    "suitability": E[v|vhat] >= v_floor                       (absolute threshold)
    "comparison" : E[v|vhat] >= max_k E[v_ik|vhat] - eps_cmp  (relative to market alternatives)

Execution regime: with probability d*(1-b) a human reviewer detects a conflicted
recommendation and replaces it with the customer-best estimate (b = automation bias).
All units are annual percentage points of return on the customer balance.
"""
import numpy as np

def simulate(alpha=0.5, sigma=1.0, lam=0.0, regime="suitability", v_floor=-0.5,
             eps_cmp=0.25, n_in=4, n_ext=8, inducements=True, review_d=0.0,
             auto_bias=0.0, firewall=False, n_cust=50_000, s_eta=1.0, seed=0):
    rng = np.random.default_rng(seed)
    J = n_in + n_ext
    is_in = np.zeros(J, bool); is_in[:n_in] = True
    # institution-level product attributes (fixed across customers, random across seeds)
    pi = rng.uniform(0.5, 1.5, n_in)            # in-house spread/fee margin
    f = np.ones(n_in)                            # funding contribution of in-house products
    c = rng.uniform(0.0, 1.0, n_ext) if inducements else np.zeros(n_ext)
    lam_eff = 0.0 if firewall else lam
    m = np.concatenate([pi + lam_eff * f, c])

    eta = rng.normal(0, s_eta, (n_cust, J))
    v = eta                                       # mu normalised to 0
    vhat = v + rng.normal(0, sigma, (n_cust, J))
    k = s_eta**2 / (s_eta**2 + sigma**2)
    ev = k * vhat                                 # posterior mean

    if regime == "suitability":
        adm = ev >= v_floor
    elif regime == "comparison":
        adm = ev >= ev.max(1, keepdims=True) - eps_cmp
    else:
        raise ValueError(regime)
    # guarantee non-empty admissible set: fall back to customer-best estimate
    best_est = ev.argmax(1)
    adm[np.arange(n_cust), best_est] = True

    score = alpha * ev + (1 - alpha) * m[None, :]
    score = np.where(adm, score, -np.inf)
    rec = score.argmax(1)

    # human review of conflicted recommendations
    conflicted = rec != best_est
    p_override = review_d * (1 - auto_bias)
    override = conflicted & (rng.random(n_cust) < p_override)
    rec = np.where(override, best_est, rec)

    idx = np.arange(n_cust)
    v_rec = v[idx, rec]
    v_fb = v.max(1)
    # full-information choice under the same alpha and regime (isolates conflict loss)
    if regime == "suitability":
        adm_fi = v >= v_floor
    else:
        adm_fi = v >= v_fb[:, None] - eps_cmp
    adm_fi[idx, v.argmax(1)] = True
    rec_fi = np.where(adm_fi, alpha * v + (1 - alpha) * m[None, :], -np.inf).argmax(1)
    return dict(
        welfare=v_rec.mean(),
        loss_total=(v_fb - v_rec).mean(),
        loss_conflict=(v_fb - v[idx, rec_fi]).mean(),
        margin=m[rec].mean(),
        share_in_house=is_in[rec].mean(),
        share_near_floor=((v_rec >= v_floor) & (v_rec < v_floor + 0.25)).mean(),
        share_unsuitable=(v_rec < v_floor).mean(),
    )

def avg(n_seeds=20, **kw):
    out = [simulate(seed=s, **kw) for s in range(n_seeds)]
    return {key: (np.mean([o[key] for o in out]), np.std([o[key] for o in out]) / np.sqrt(n_seeds))
            for key in out[0]}
