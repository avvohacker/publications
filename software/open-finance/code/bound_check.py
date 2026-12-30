"""Numerical check of the analytical results (Propositions 1, 3 and 4) on simulated customers."""
import numpy as np
from advice_model import avg

def check_bound(n=100_000, seed=1):
    """Proposition 1(i): conflict loss <= min{(1-a)/a * range(m), max(0, vFB - vmin)} under full information."""
    rng = np.random.default_rng(seed); n_in, n_ext, vmin = 4, 8, -0.5
    pi = rng.uniform(.5, 1.5, n_in); c = rng.uniform(0, 1, n_ext)
    worst = -np.inf
    for lam in (0.0, 1.0):
        m = np.concatenate([pi + lam, c]); dm = m.max() - m.min()
        v = rng.normal(0, 1, (n, n_in + n_ext))
        for a in (0.25, 0.5, 0.75):
            adm = v >= vmin; adm[np.arange(n), v.argmax(1)] = True
            j = np.where(adm, a * v + (1 - a) * m, -np.inf).argmax(1)
            loss = v.max(1) - v[np.arange(n), j]
            bound = np.minimum((1 - a) / a * dm, np.maximum(v.max(1) - vmin, 0))
            worst = max(worst, (loss - bound).max())
    return worst

def check_prop3_prop4():
    base = dict(alpha=0.25, sigma=0.5, lam=1.0, n_seeds=20, n_cust=50_000)
    LB = avg(**{**base, "alpha": 1.0})["loss_total"][0]           # best-estimate engine
    L0 = avg(**base)["loss_total"][0]                              # no review
    Lcmp = avg(**base, regime="comparison")["loss_total"][0]
    out = {"E[L^B]": LB, "E[L^0]": L0, "Prop 3: E[L_cmp]-E[L^B] (<= 0.25)": Lcmp - LB}
    for b in (0.0, 0.5, 0.9):
        sim = avg(**base, review_d=0.8, auto_bias=b)["loss_total"][0]
        formula = LB + (1 - 0.8 * (1 - b)) * (L0 - LB)
        out[f"Prop 4, b={b}: simulated vs eq.(6)"] = (sim, formula)
    return out

if __name__ == "__main__":
    print("Prop 1 bound: max(loss - bound) =", check_bound(), "(must be <= 0)")
    for k, v in check_prop3_prop4().items(): print(k, v)
