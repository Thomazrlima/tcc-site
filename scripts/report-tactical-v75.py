from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];D=R/'docs';p=json.loads((D/'tactical-summary-v74.json').read_text());v=json.loads((D/'tactical-experiment-v75.json').read_text());a=json.loads((D/'current-latam-tactical-v75-audit.json').read_text());b=json.loads((D/'espn-biometry-v75-audit.json').read_text())
summary={'method':v['method']+' Local exact-role percentiles first; if fewer than 15 nonconstant observations, explicitly labelled same-league macroposition fallback, also n>=15. Candidates remain exact-role filtered.','latam':a,'biometry':b,'scenarios':len(v['results']),'differentOrder':sum(r['sameOrder'] is False for r in v['results']),'sameOrder':sum(r['sameOrder'] is True for r in v['results']),'insufficient':sum(r['sameOrder'] is None for r in v['results']),'results':[{'role':r['role'],'budget':r['budget'],'pool':r['pool'],'overlap':r['overlap'],'sameOrder':r['sameOrder'],'eligible':{k:c['eligible'] for k,c in r['clubs'].items()},'sensitivity':{k:c['sensitivity'] for k,c in r['clubs'].items()}}for r in v['results']]}
(D/'tactical-summary-v75.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#c5d0d9','xtick.color':'#c5d0d9','ytick.color':'#c5d0d9','axes.edgecolor':'#43515b','text.color':'#f1f5f5','axes.titlecolor':'#f1f5f5','font.size':11})
fig,axs=plt.subplots(1,3,figsize=(16,7),facecolor='#12191f',gridspec_kw={'width_ratios':[1.1,1,1.2]});fig.suptitle('HALFTIME / Encaixe com evidência',x=.055,y=.96,ha='left',fontsize=25,fontweight='bold');fig.text(.055,.90,'2026 · Brasil A/B, Argentina, Chile e Peru · triagem experimental',fontsize=13,color='#b6c3ce')
for ax in axs:ax.set_facecolor('#18242b')
names=['Centroav.','Ponta E','Ponta D','Meia central','Volante','Zagueiro','Lateral E','Lateral D','Goleiro'];prev=[r for r in p['results'] if r['budget']==3000000];cur=[r for r in summary['results'] if r['budget']==3000000];ys=np.arange(len(names));ax=axs[0]
ax.barh(ys-.19,[r['eligible']['8718'] for r in prev],height=.35,color='#667c88',label='Brasil A/B');ax.barh(ys+.19,[r['eligible']['8718'] for r in cur],height=.35,color='#40c6a0',label='5 ligas + referência ampliada');ax.set_yticks(ys,names);ax.invert_yaxis();ax.set_title('Candidatos com evidência\nSport, até €3 milhões',loc='left',fontweight='bold');ax.legend(loc='lower right',frameon=False,labelcolor='white',fontsize=9)
ax=axs[1];keys=['differentOrder','sameOrder','insufficient'];cols=['#40c6a0','#667c88','#e7ae61'];left=np.zeros(2)
for key,color,label in zip(keys,cols,['Ordem diferente','Ordem igual','Sem comparação']):
 vals=np.array([p[key],summary[key]]);ax.barh(['V74','V75'],vals,left=left,color=color,label=label,height=.5)
 for i,v0 in enumerate(vals):
  if v0:ax.text(left[i]+v0/2,i,str(v0),va='center',ha='center',color='#12191f',fontweight='bold')
 left+=vals
ax.set_xlim(0,36);ax.invert_yaxis();ax.set_title('Sport × Flamengo\n36 cenários',loc='left',fontweight='bold');ax.legend(loc='lower center',bbox_to_anchor=(.5,-.18),frameon=False,labelcolor='white',fontsize=9)
ax=axs[2];r=next(r for r in v['results'] if r['role']=='Centre-Forward' and r['budget']==3000000)
clubs=['8718','614','189'];inc=[r['clubs'][k]['incumbent']['score'] for k in clubs];cands=[r['clubs'][k]['top'][0]['score'] for k in clubs];cn=[r['clubs'][k]['top'][0]['name'] for k in clubs];y=np.arange(3);ax.barh(y-.18,inc,height=.34,color='#667c88',label='Referência do elenco');ax.barh(y+.18,cands,height=.34,color='#40c6a0',label='Primeiro candidato');ax.set_yticks(y,['Sport','Flamengo','Boca']);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_title('Centroavante até €3 mi\nnota conservadora',loc='left',fontweight='bold')
for i,(x,n) in enumerate(zip(cands,cn)):ax.text(x+1,i+.18,f'{x:.1f}',va='center',fontsize=9)
for i,x in enumerate(inc):ax.text(x+1,i-.18,f'{x:.1f}',va='center',fontsize=9)
ax.legend(loc='lower center',bbox_to_anchor=(.5,-.18),frameon=False,labelcolor='white',fontsize=9)
fig.text(.055,.035,'O score é uma regra de triagem com fontes observadas; não prevê sucesso de contratação. O orçamento usa valor de mercado datado, não preço de transferência.',fontsize=10,color='#b6c3ce');fig.subplots_adjust(left=.10,right=.97,top=.80,bottom=.18,wspace=.35);fig.savefig(D/'halftime-encaixe-v75.png',dpi=140,facecolor=fig.get_facecolor(),bbox_inches='tight')
