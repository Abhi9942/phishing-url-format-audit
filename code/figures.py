"""Rebuild both manuscript figures using matplotlib 3.10.7."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
plt.rcParams.update({'font.size':10,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
def save(fig,i):
 fig.tight_layout()
 for ext in ['pdf','png']:fig.savefig('figure'+str(i)+'.'+ext,dpi=350,bbox_inches='tight')
d=pd.read_csv('matched.csv')
fig,ax=plt.subplots(figsize=(6.4,2.6))
for j,k in enumerate(['slash','path','query']):
 a,b=d[d.kind==k][['stripped','primary']].mean()*100
 ax.plot([a,b],[j,j],color='#879299',lw=2)
 for x,c,m,l in [(a,'#006360','o','Origin only'),(b,'#9e4220','s','Full URL')]:
  ax.scatter(x,j,color=c,marker=m,s=40,label=l if not j else None,zorder=3)
  ax.text(x,j+.13,f'{x:.1f}',ha='center',va='bottom',fontsize=9)
ax.set(yticks=[0,1,2],yticklabels=['Root slash','Non-root path','Query'],ylim=(-.35,2.55),xlim=(-3,106),xlabel='Alerts per 100 directory links')
ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False)
save(fig,2)
a=pd.read_csv('results/e2_results.csv')
a=a[(a.test=='urlset')&(a.subset=='all')]
fig,axes=plt.subplots(1,3,figsize=(6.8,2.85))
for ax,key,l,scale in zip(axes,['fpr','rec','roc'],['FPR (%)','Recall (%)','ROC-AUC'],[100,100,1]):
 v=a.pivot(index='seed',columns='config',values=key)[['combined','combined_aug']]*scale
 for pair in v.to_numpy():ax.plot([0,1],pair,'o-',color='#145b73',alpha=.75,ms=4,lw=1.1)
 ax.set(xticks=[0,1],xticklabels=['Mixed','Mixed+A'],xlim=(-.25,1.25),title=l)
 ax.tick_params(labelsize=8.5);ax.grid(axis='y',alpha=.25)
save(fig,1)
