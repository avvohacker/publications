import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from advice_model import avg, simulate

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,
    "axes.edgecolor":"#52514e","axes.labelcolor":"#0b0b0b","xtick.color":"#52514e","ytick.color":"#52514e",
    "axes.grid":True,"grid.color":"#e4e3df","grid.linewidth":0.6,"savefig.dpi":300})
C=["#2a78d6","#eb6834","#1baf7a","#eda100"]; MK=["o","s","^","D"]; INK="#0b0b0b"; INK2="#52514e"
NS, NC = 20, 50000
res = {}

import sys
ONLY=sys.argv[1] if len(sys.argv)>1 else None
# ---------- Figure 2: loss vs data precision ----------
sig = [2.0,1.5,1.0,0.75,0.5,0.35,0.25,0.15,0.05]
alphas=[1.0,0.75,0.5,0.25]
fig,ax=plt.subplots(figsize=(6.3,3.4))
res["fig2"]={}
for k,a in enumerate(alphas):
    tot=[];con=[]
    for s in sig:
        r=avg(n_seeds=NS,n_cust=NC,alpha=a,sigma=s); tot.append(r["loss_total"][0]); con.append(r["loss_conflict"][0])
    res["fig2"][a]=dict(sigma=sig,total=tot,conflict=con)
    ax.plot(sig,tot,color=C[k],lw=2,marker=MK[k],ms=4.5,label=f"α = {a:g}")
    ax.axhline(np.mean(con),color=C[k],lw=1.2,ls=(0,(4,3)))
    if a in (0.5,0.25): ax.annotate(f"α = {a:g}",xy=(sig[-1],tot[-1]),xytext=(6,4),textcoords="offset points",va="bottom",fontsize=8,color=INK)
    if a==0.75: ax.annotate("α = 1 and 0.75",xy=(sig[-1],tot[-1]),xytext=(6,4),textcoords="offset points",va="bottom",fontsize=8,color=INK)
ax.set_xlim(2.05,0.0); ax.set_ylim(0,None)
ax.set_xlabel("Noise of the advisor's signal σ  (right = richer Open Finance data)")
ax.set_ylabel("Expected customer loss (p.p. per year)")
ax.legend(frameon=False,fontsize=8,loc="upper right",title="Solid: total loss\nDashed: conflict loss",title_fontsize=7.5)
fig.tight_layout(); fig.savefig("figures/fig2_loss_precision.png"); plt.close()

# ---------- Figure 3: funding shadow value ----------
lams=[0,0.25,0.5,0.75,1.0,1.5,2.0]
out={"no_fw":{"share":[],"loss":[]},"fw":{"share":[],"loss":[]}}
for l in lams:
    for key,fw in (("no_fw",False),("fw",True)):
        r=avg(n_seeds=NS,n_cust=NC,alpha=0.5,sigma=0.5,lam=l,firewall=fw)
        out[key]["share"].append(r["share_in_house"][0]); out[key]["loss"].append(r["loss_total"][0])
res["fig3"]=dict(lam=lams,**out)
fig,axs=plt.subplots(1,2,figsize=(6.3,2.9))
for ax,metric,yl in ((axs[0],"share","Share of in-house recommendations"),(axs[1],"loss","Expected customer loss (p.p. per year)")):
    for k,(key,lab) in enumerate((("no_fw","Funding target in advisory objective"),("fw","Firewall (λ excluded)"))):
        y=np.array(out[key][metric])*(100 if metric=="share" else 1)
        ax.plot(lams,y,color=C[k],lw=2,marker=MK[k],ms=4.5,label=lab)
    ax.set_xlabel("Shadow value of funding λ"); ax.set_ylabel(yl+(" (%)" if metric=="share" else ""),fontsize=8.5)
    ax.set_ylim(0,None)
axs[0].legend(frameon=False,fontsize=7.5,loc="lower right")
fig.tight_layout(); fig.savefig("figures/fig3_funding.png"); plt.close()

# ---------- Figure 4: governance regimes ----------
base=dict(alpha=0.25,sigma=0.5,lam=1.0)
sc=[("Suitability only",dict()),
    ("Suitability + firewall",dict(firewall=True)),
    ("Comparison with market alternatives",dict(regime="comparison")),
    ("Human review, automation bias b = 0",dict(review_d=0.8,auto_bias=0.0)),
    ("Human review, b = 0.5",dict(review_d=0.8,auto_bias=0.5)),
    ("Human review, b = 0.9",dict(review_d=0.8,auto_bias=0.9)),
    ("Firewall + comparison + review (b = 0.5)",dict(firewall=True,regime="comparison",review_d=0.8,auto_bias=0.5))]
vals=[];shares=[];ses=[]
for lab,kw in sc:
    r=avg(n_seeds=NS,n_cust=NC,**{**base,**kw}); vals.append(r["loss_total"][0]); ses.append(r["loss_total"][1]); shares.append(r["share_in_house"][0])
fb=avg(n_seeds=NS,n_cust=NC,alpha=1.0,sigma=0.5)["loss_total"][0]
res["fig4"]=dict(labels=[s[0] for s in sc],loss=vals,se=ses,share_in_house=shares,aligned_benchmark=fb)
fig,ax=plt.subplots(figsize=(6.3,3.1))
y=np.arange(len(sc))[::-1]
ax.set_axisbelow(True); ax.barh(y,vals,color=C[0],height=0.55)
for yi,v,s in zip(y,vals,shares): ax.text(v+0.01,yi,f"{v:.2f}  (in-house {s*100:.0f}%)",va="center",fontsize=7.5,color=INK)
ax.axvline(fb,color=INK2,lw=1,ls=(0,(4,3))); ax.text(fb+0.01,-0.75,"aligned engine (α = 1)",fontsize=7,color=INK2,ha="left")
ax.set_yticks(y); ax.set_yticklabels([s[0] for s in sc],fontsize=8); ax.grid(axis="y",visible=False)
ax.set_xlabel("Expected customer loss (p.p. per year)"); ax.set_xlim(0,max(vals)*1.45); ax.set_ylim(-1,len(sc)-0.4)
fig.tight_layout(); fig.savefig("figures/fig4_governance.png"); plt.close()

# Passing any argument (e.g. `python3 figures.py figs`) regenerates the figures only.
if ONLY: raise SystemExit
# ---------- Robustness table ----------
rob={}
for label,extra in [("Baseline",{}),("No inducements on external products",dict(inducements=False)),
                    ("Larger product universe (8 in-house, 24 external)",dict(n_in=8,n_ext=24)),
                    ("Stricter suitability floor (v_floor = 0)",dict(v_floor=0.0))]:
    row={}
    for a in (0.5,0.25):
        lo=avg(n_seeds=NS,n_cust=NC,alpha=a,sigma=2.0,**extra); hi=avg(n_seeds=NS,n_cust=NC,alpha=a,sigma=0.1,**extra)
        row[f"a{a}"]=dict(total_low=lo["loss_total"][0],total_high=hi["loss_total"][0],conflict=hi["loss_conflict"][0])
    row["lam"]=[avg(n_seeds=NS,n_cust=NC,alpha=0.5,sigma=0.5,lam=l,**extra)["loss_conflict"][0] for l in (0,1,2)]
    row["cmp"]=avg(n_seeds=NS,n_cust=NC,alpha=0.0,sigma=0.5,lam=2,regime="comparison",**extra)["loss_conflict"][0]
    rob[label]=row
res["robust"]=rob
# headline numbers
for a in (1.0,0.75,0.5,0.25,0.0):
    lo=avg(n_seeds=NS,n_cust=NC,alpha=a,sigma=2.0); hi=avg(n_seeds=NS,n_cust=NC,alpha=a,sigma=0.1)
    res.setdefault("welfare",{})[a]=dict(w_low=lo["welfare"][0],w_high=hi["welfare"][0],m_low=lo["margin"][0],m_high=hi["margin"][0],
        conflict=hi["loss_conflict"][0],unsuit_low=lo["share_unsuitable"][0],unsuit_high=hi["share_unsuitable"][0])
json.dump(res,open("results.json","w"),indent=1,default=float)
print(json.dumps(res,indent=1,default=lambda x: round(float(x),3))[:6000])
