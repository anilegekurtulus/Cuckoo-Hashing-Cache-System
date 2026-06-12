import matplotlib.pyplot as plt
from pathlib import Path
out = Path('/mnt/data/cuckoo_cache_project/assets/ui_mock.png')
fig, ax = plt.subplots(figsize=(10,5.6))
ax.axis('off')
ax.text(0.5,0.93,'Cuckoo Cache System - Web Interface',ha='center',fontsize=18,fontweight='bold')
# Sidebar
ax.add_patch(plt.Rectangle((0.03,0.1),0.26,0.76,fill=False,lw=2))
ax.text(0.16,0.8,'Cache Operation',ha='center',fontsize=13,fontweight='bold')
for i,t in enumerate(['Key: user:1','Value: Anil','TTL: 0','SET   GET   DELETE']):
    ax.add_patch(plt.Rectangle((0.06,0.68-i*0.12),0.20,0.06,fill=False,lw=1.5))
    ax.text(0.16,0.71-i*0.12,t,ha='center',va='center',fontsize=10)
# Metrics
for i,t in enumerate(['Items\n12','Cells\n32','Load\n37.5%','Rule\n50%']):
    ax.add_patch(plt.Rectangle((0.35+i*0.145,0.74),0.12,0.12,fill=False,lw=1.5))
    ax.text(0.41+i*0.145,0.80,t,ha='center',va='center',fontsize=10)
# Table
ax.add_patch(plt.Rectangle((0.35,0.22),0.34,0.44,fill=False,lw=2))
ax.text(0.52,0.62,'Visual Hash Tables',ha='center',fontsize=12,fontweight='bold')
for y in [0.55,0.48,0.41,0.34,0.27]:
    ax.plot([0.36,0.68],[y,y],lw=1)
for x in [0.44,0.56]:
    ax.plot([x,x],[0.22,0.58],lw=1)
ax.text(0.40,0.56,'Index',ha='center',fontsize=9)
ax.text(0.50,0.56,'T1',ha='center',fontsize=9)
ax.text(0.62,0.56,'T2',ha='center',fontsize=9)
# trace
ax.add_patch(plt.Rectangle((0.72,0.22),0.24,0.44,fill=False,lw=2))
ax.text(0.84,0.62,'Step Trace',ha='center',fontsize=12,fontweight='bold')
for i,t in enumerate(['Check T1[h1(key)]','Kick occupied item','Move to T2[h2(key)]','Cycle -> Rehash']):
    ax.text(0.74,0.54-i*0.08,'• '+t,fontsize=9)
plt.tight_layout()
fig.savefig(out,dpi=180)
