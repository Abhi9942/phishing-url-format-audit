"""Generate figures from the release tables. No network or model artifacts required."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd,numpy as np
plt.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
def save(fig,n):
 fig.tight_layout()
 for ext in ['pdf','png']:fig.savefig(f'Fig{n}.'+ext,dpi=350,bbox_inches='tight')
blue='#134968';red='#ab4423';green='#007162'
d=pd.read_csv('factorial.csv')
a=d[d.config=='M'].copy();y=np.arange(len(a))
fig,ax=plt.subplots(figsize=(6.6,3.9))
for i,r in enumerate(a.itertuples()):
 ax.plot([r.bare/20,r.slash/20],[i,i],color='#9aa7b1',lw=1.6)
ax.scatter(a.bare/20,y,s=22,c=blue,marker='o',label='No root slash',zorder=3)
ax.scatter(a.slash/20,y,s=25,c=red,marker='x',label='Root slash',zorder=3)
ax.set(yticks=y,yticklabels=a['query'].replace('none','No query'),xlim=(-2,103),xlabel='Legitimate origins flagged (%)')
ax.invert_yaxis();ax.grid(axis='x',alpha=.25);ax.legend(frameon=False,loc='lower right')
save(fig,1)
d=pd.read_csv('scores.csv');d=d[(d.test=='U')&d.config.isin(['M','MA'])]
fig,axes=plt.subplots(1,3,figsize=(6.8,2.85))
for ax,key,l,scale in zip(axes,['fpr','rec','roc'],['FPR (%)','Recall (%)','ROC-AUC'],[100,100,1]):
 v=d.pivot(index='seed',columns='config',values=key)[['M','MA']]*scale
 for pair in v.to_numpy():ax.plot([0,1],pair,'o-',color=blue,alpha=.68,ms=3.5,lw=1)
 ax.set(xticks=[0,1],xticklabels=['M','M+A'],xlim=(-.25,1.25),title=l)
 ax.tick_params(labelsize=8);ax.grid(axis='y',alpha=.25)
save(fig,2)
e=pd.read_csv('external.csv');e=e[(e.level=='set')&(e.kind=='all')]
fig,axes=plt.subplots(1,2,figsize=(6.7,3.1))
for ax,srcs,title in zip(axes,[['article','directory','Tranco'],['PhishTank','OpenPhish']],['Alerts on legitimate samples (%)','Recall on phishing feeds (%)']):
 for i,src in enumerate(srcs):
  for j,(cfg,col,label) in enumerate([('P',blue,'P'),('PH','#777777','P-H'),('PA','#805496','P+A'),('M',red,'M'),('MA',green,'M+A')]):
   u=100*e[(e.source==src)&(e.config==cfg)].rate
   ax.errorbar(i+(j-2)*.135,u.mean(),yerr=[[u.mean()-u.min()],[u.max()-u.mean()]],fmt='o',ms=5,color=col,capsize=2,label=label if i==0 else None)
 ax.set(xticks=range(len(srcs)),xticklabels=[x.capitalize() if x.islower() else x for x in srcs],ylim=(-5,105),title=title)
 ax.grid(axis='y',alpha=.25)
fig.legend(*axes[0].get_legend_handles_labels(),ncol=5,loc='lower center',bbox_to_anchor=(.5,-.10),frameon=False)
save(fig,3)
