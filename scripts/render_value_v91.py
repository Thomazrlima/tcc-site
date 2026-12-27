#!/usr/bin/env python3
import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
p=argparse.ArgumentParser();p.add_argument('metrics',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
x=json.loads(a.metrics.read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.facecolor':'white','figure.facecolor':'#F5F6F8','text.color':'#17263B','axes.labelcolor':'#17263B','xtick.color':'#334155','ytick.color':'#334155'})
fig,ax=plt.subplots(1,3,figsize=(15,5.5),gridspec_kw={'width_ratios':[1,1.18,1]})
fig.subplots_adjust(top=.76,bottom=.18,left=.065,right=.98,wspace=.37)
fig.text(.065,.93,'Halftime  |  Diagnóstico da projeção financeira',fontsize=23,weight='bold',color='#10263F')
fig.text(.065,.86,'Avaliações reais com data • horizonte fixo de seis meses • seleção temporal sem observar o alvo',fontsize=12,color='#475569')
blue='#087E8B'; gray='#A9B5C4'; orange='#C98B3E'
years=['2025','2026']; pos=np.arange(2); w=.26
for j,(k,label,color) in enumerate([('persistence','Último preço',gray),('chosen_calibrated','Projeção V91',blue)]):
 vals=[x['horizon_results'][y]['prior_budget']['300000']['persistence' if k=='persistence' else 'calibrated']['mae_log'] for y in years]
 ax[0].bar(pos+(j-.5)*w,vals,w,color=color,label=label)
 for z,v in zip(pos+(j-.5)*w,vals):ax[0].text(z,v+.006,f'{v:.3f}'.replace('.',','),ha='center',fontsize=9,weight='bold')
ax[0].set(xticks=pos,xticklabels=years,ylim=(0,.36),ylabel='MAE log (menor é melhor)',title='1  |  Erro até €300 mil na origem')
ax[0].legend(loc='upper left',frameon=False,fontsize=9)
ax[0].grid(axis='y',alpha=.2)
# Bias explicitly define populations. Historical descriptive selected on outcome versus true forecast selected prior.
labels=['Legado\n2025¹','Nível V91\n2026¹','Previsão\n2025²','Previsão\n2026²']
v=[x['legacy']['300000']['above'],x['level_results']['2026']['chosen_calibrated']['budget']['300000']['above'],x['horizon_results']['2025']['prior_budget']['300000']['calibrated']['above'],x['horizon_results']['2026']['prior_budget']['300000']['calibrated']['above']]
p2=np.arange(4); ax[1].bar(p2,v,color=[orange,orange,blue,blue],width=.63)
for z,t in zip(p2,v):ax[1].text(z,t+.025,f'{100*t:.1f}%'.replace('.',','),ha='center',fontsize=10,weight='bold')
ax[1].set(xticks=p2,xticklabels=labels,ylim=(0,1.08),title='2  |  Projeção maior que avaliação',ylabel='Proporção')
ax[1].yaxis.set_major_formatter(PercentFormatter(1));ax[1].grid(axis='y',alpha=.2)
# interval coverage
g=x['conditional_band_intervals']['2026']['prior_price_le_300k']; vv=[g['coverage'],g['lower_above_target'],g['upper_below_target']]
ax[2].bar([0,1,2],vv,color=[blue,orange,gray],width=.6)
for z,vv0 in zip(range(3),vv):ax[2].text(z,vv0+.023,f'{100*vv0:.1f}%'.replace('.',','),ha='center',fontsize=10,weight='bold')
ax[2].set(xticks=[0,1,2],xticklabels=['Avaliação\ndentro','Limite inferior\nacima','Limite superior\nabaixo'],ylim=(0,1.08),title='3  |  Incerteza em 2026 (n=303)',ylabel='Proporção')
ax[2].yaxis.set_major_formatter(PercentFormatter(1));ax[2].grid(axis='y',alpha=.2)
fig.text(.065,.07,'¹ Atletas filtrados pelo preço observado no alvo (viés de seleção).  ² Atletas filtrados pelo preço anterior, disponível antes da previsão.',fontsize=10,color='#475569')
fig.text(.065,.027,'Não são métricas diretamente equivalentes. Uma previsão maior que o mercado não comprova ganho de investimento nem preço de transferência.',fontsize=10,color='#475569')
fig.savefig(a.output,dpi=180,bbox_inches='tight');plt.close(fig)
