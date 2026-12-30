"""Recompute every number quoted in the paper and report mean and standard error across replications."""
from advice_model import avg
NS, NC = 20, 50000
rows = []
def chk(label, quoted, key, scale=1.0, **kw):
    r = avg(n_seeds=NS, n_cust=NC, **kw)
    m, se = r[key][0]*scale, r[key][1]*scale
    rows.append((label, quoted, f"{m:.4f}", f"{se:.4f}"))
# Section 4.1 / Figure 2
for a,q2,q0 in [(1.0,"0.90","~0"),(0.5,"1.09","0.12"),(0.25,"1.35","0.56")]:
    chk(f"Total loss α={a}, σ=2", q2, "loss_total", alpha=a, sigma=2.0)
    chk(f"Total loss α={a}, σ=0.05", q0, "loss_total", alpha=a, sigma=0.05)
    chk(f"Conflict loss α={a}", {1.0:"0",0.5:"0.11",0.25:"0.56"}[a], "loss_conflict", alpha=a, sigma=0.05)
chk("Unsuitable share α=0.25, σ=2", "21%", "share_unsuitable", 100, alpha=0.25, sigma=2.0)
chk("Unsuitable share α=0.25, σ=0.1", "0.5%", "share_unsuitable", 100, alpha=0.25, sigma=0.1)
for a,q in [(1.0,"0.995"),(0.5,"0.93"),(0.25,"0.65")]:
    r = avg(n_seeds=NS, n_cust=NC, alpha=a, sigma=0.1)
    vfb = r["welfare"][0] + r["loss_total"][0]
    rows.append((f"Customer agility A^C α={a}, σ=0.1", q, f"{r['welfare'][0]/vfb:.4f}", "-"))
# Section 4.2 / Figure 3
for l,qs,ql in [(0,"56%","0.30"),(1,"90%","0.58"),(2,"99%","-")]:
    chk(f"In-house share λ={l}", qs, "share_in_house", 100, alpha=0.5, sigma=0.5, lam=l)
    chk(f"Total loss λ={l}", ql, "loss_total", alpha=0.5, sigma=0.5, lam=l)
# Section 4.3 / Figure 4
base = dict(alpha=0.25, sigma=0.5, lam=1.0)
for lab,q,kw in [("Suitability only","0.93 (99%)",{}),("Firewall","0.73",dict(firewall=True)),
                 ("Comparison","0.20 (45%)",dict(regime="comparison")),("Review b=0","0.32",dict(review_d=0.8,auto_bias=0.0)),
                 ("Review b=0.5","0.63",dict(review_d=0.8,auto_bias=0.5)),("Review b=0.9","0.87",dict(review_d=0.8,auto_bias=0.9)),
                 ("Firewall + comparison + review (b = 0.5)","0.19",dict(firewall=True,regime="comparison",review_d=0.8,auto_bias=0.5))]:
    chk(f"Fig.4 {lab}: loss", q, "loss_total", **{**base, **kw})
    chk(f"Fig.4 {lab}: in-house share", "", "share_in_house", 100, **{**base, **kw})
chk("Aligned benchmark α=1, σ=0.5", "0.17", "loss_total", alpha=1.0, sigma=0.5)
with open("number_audit.md","w") as f:
    f.write("| Quantity | Quoted in paper | Recomputed mean | Std. error |\n|---|---|---|---|\n")
    for r in rows: f.write("| " + " | ".join(r) + " |\n")
print(open("number_audit.md").read())
print("max SE (loss, p.p.):", max(float(r[3]) for r in rows if r[3]!='-' and 'share' not in r[0] and 'Unsuitable' not in r[0]))

# Table 3 (robustness): values written in the table, recomputed from scratch
import json
TABLE3 = {
 "Baseline": ({}, "1.09 → 0.12 (0.11)", "1.35 → 0.57 (0.56)", "0.11 / 0.40 / 0.59", "0.03"),
 "No inducements": (dict(inducements=False), "1.23 → 0.26 (0.25)", "1.39 → 0.80 (0.79)", "0.25 / 0.54 / 0.62", "0.03"),
 "Larger product universe": (dict(n_in=8, n_ext=24), "1.35 → 0.14 (0.13)", "1.72 → 0.69 (0.68)", "0.13 / 0.48 / 0.68", "0.03"),
 "Stricter floor": (dict(v_floor=0.0), "1.06 → 0.12 (0.11)", "1.20 → 0.47 (0.46)", "0.11 / 0.37 / 0.51", "0.03"),
}
with open("number_audit.md", "a") as f:
    f.write("\n\n## Table 3 (robustness)\n\n| Variant | Column | Quoted | Recomputed |\n|---|---|---|---|\n")
    for name, (kw, q1, q2, q3, q4) in TABLE3.items():
        for a, q in ((0.5, q1), (0.25, q2)):
            lo = avg(n_seeds=NS, n_cust=NC, alpha=a, sigma=2.0, **kw); hi = avg(n_seeds=NS, n_cust=NC, alpha=a, sigma=0.1, **kw)
            f.write(f"| {name} | α={a} | {q} | {lo['loss_total'][0]:.2f} → {hi['loss_total'][0]:.2f} ({hi['loss_conflict'][0]:.2f}) |\n")
        lams = [avg(n_seeds=NS, n_cust=NC, alpha=0.5, sigma=0.5, lam=l, **kw)["loss_conflict"][0] for l in (0, 1, 2)]
        f.write(f"| {name} | λ = 0/1/2 | {q3} | {' / '.join(f'{x:.2f}' for x in lams)} |\n")
        c = avg(n_seeds=NS, n_cust=NC, alpha=0.0, sigma=0.5, lam=2, regime="comparison", **kw)["loss_conflict"][0]
        f.write(f"| {name} | comparison | {q4} | {c:.2f} |\n")
print(open("number_audit.md").read().split("## Table 3")[1])

# Derived shares quoted in Sections 4.1 and 4.2
lo = avg(n_seeds=NS, n_cust=NC, alpha=0.25, sigma=2.0); hi = avg(n_seeds=NS, n_cust=NC, alpha=0.25, sigma=0.05)
l0 = avg(n_seeds=NS, n_cust=NC, alpha=0.5, sigma=0.5, lam=0)["loss_total"][0]; l1 = avg(n_seeds=NS, n_cust=NC, alpha=0.5, sigma=0.5, lam=1)["loss_total"][0]
with open("number_audit.md", "a") as f:
    f.write("\n\n## Derived shares\n\n| Quantity | Quoted | Recomputed |\n|---|---|---|\n")
    f.write(f"| Share of total loss due to objective, α=0.25, σ=2 | 42% | {100*lo['loss_conflict'][0]/lo['loss_total'][0]:.1f}% |\n")
    f.write(f"| Share of total loss due to objective, α=0.25, σ=0.05 | >99% | {100*hi['loss_conflict'][0]/hi['loss_total'][0]:.1f}% |\n")
    f.write(f"| Ratio of losses λ=1 / λ=0 ('nearly doubles') | ~2 | {l1/l0:.2f} |\n")
