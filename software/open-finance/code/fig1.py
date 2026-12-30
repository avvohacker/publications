import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({"font.family":"DejaVu Sans","savefig.dpi":300})
INK="#0b0b0b"; INK2="#52514e"; BLUE="#2a78d6"; ORG="#eb6834"; LB="#eaf2fc"; LO="#fdeee7"; GR="#f3f3f1"
fig,ax=plt.subplots(figsize=(6.6,4.2)); ax.set_xlim(-1,101); ax.set_ylim(-3,62); ax.axis("off")
def box(x,y,w,h,title,body,fc,ec):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.4,rounding_size=1.2",fc=fc,ec=ec,lw=1))
    ax.text(x+w/2,y+h-2.2,title,ha="center",va="top",fontsize=7.0,fontweight="bold",color=INK)
    ax.text(x+w/2,y+h-6.2,body,ha="center",va="top",fontsize=6.0,color=INK2,linespacing=1.35)
def arrow(x1,y1,x2,y2,c=INK2):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=9,lw=1,color=c))
# dimensions
box(0,45,28,15,"(a) Information access","Open Finance data scope,\npermissions and precision\nof customer profiles (σ)",GR,INK2)
box(0,26,28,15,"(b) Recommendation objective","weight on customer value (α),\nproduct margins and inducements,\nshadow value of funding (λ)",GR,INK2)
box(0,7,28,15,"(c) Decision authority","guided choice, hybrid advice,\nautomated execution, agentic\nautonomy; review (d), bias (b)",GR,INK2)
box(36,26,27,15,"Recommendation r","admissible set S\n(suitability or comparison\nwith market alternatives)",LB,BLUE)
for y in (52.5,33.5,14.5): arrow(29,y,35.3,33.5)
box(72,40,28,15,"Customer financial agility","capacity to reallocate savings,\nreduce cost of debt and adapt\nto shocks in own interest",LB,BLUE)
box(72,12,28,15,"Institutional strategic agility","capacity to steer customer\nbalances, defend margins and\nmeet funding targets",LO,ORG)
arrow(64,36,71.3,46,BLUE); arrow(64,31,71.3,20,ORG)
ax.text(49.5,20,"alignment depends on (b) and (c),\nnot on the richness of (a)",ha="center",va="center",fontsize=6.3,color=INK2,style="italic")
ax.add_patch(FancyBboxPatch((0,-2.4),100,6.2,boxstyle="round,pad=0.3,rounding_size=1",fc="white",ec=INK2,lw=0.8,ls=(0,(3,2))))
ax.text(50,0.8,"Governance criteria:  G1 transparent recommendation objective (α)  ·  G2 consideration of market alternatives (S)\nG3 traceable human intervention (d, b)  ·  G4 separation of advisory assessments from funding targets (λ)",
        ha="center",va="center",fontsize=6.0,color=INK,linespacing=1.4)
fig.tight_layout(pad=0.2); fig.savefig("figures/fig1_framework.png"); 
