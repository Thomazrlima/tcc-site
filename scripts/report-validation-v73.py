"""Aggregate public diagnostic figure; player-level records stay private."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parents[1];D=R/'docs'
coverage=json.loads((D/'data-coverage-matrix-v73.json').read_text())
price=json.loads((D/'market-reference-validation-v73.json').read_text())['reports']['2026_observed']
sport=json.loads((D/'club-ranking-validation-v73.json').read_text())
current={r['league']:r for r in coverage if r['year']==2026 and (r['view']=='current_CBF_ESPN_cohort' or (r['view']=='primary' and r['league'] not in ['BRA1','BRA2']))}
labels=['BRA1','BRA2','BRA3','BRA4','ARG','CLPD','COL1','ECU1','MEX1','PER1','URU1','BOL1']
names=['Brasil A','Brasil B','Brasil C','Brasil D','Argentina','Chile','Colômbia','Equador','México','Peru','Uruguai','Bolívia']
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#b2c4cf','xtick.color':'#b2c4cf','ytick.color':'#b2c4cf','axes.edgecolor':'#41515d','text.color':'#f0f5f5','axes.titlecolor':'#f0f5f5','font.size':11})
fig,axs=plt.subplots(2,2,figsize=(15,10),facecolor='#101c25',gridspec_kw={'wspace':.35,'hspace':.55})
fig.suptitle('HALFTIME  /  Auditoria de evidências e modelos',x=.06,y=.98,ha='left',fontsize=23,fontweight='bold')
fig.text(.06,.935,'2026 · dados observados, sem substituição de lacunas por zero',fontsize=13,color='#a8b9c6')
for ax in axs.flat: ax.set_facecolor('#162630')
ax=axs[0,0];y=np.arange(len(labels));p=[100*current[k]['active_market']/current[k]['active'] for k in labels];c=[100*current[k]['active_min_goals_assists_market']/current[k]['active'] for k in labels]
ax.barh(y,p,color='#466b81',height=.75,label='Preço datado');ax.barh(y,c,color='#38c89e',height=.39,label='Preço + min + G + A')
ax.set_yticks(y,names);ax.invert_yaxis();ax.set_xlim(0,108);ax.axvline(70,color='#e8ad50',linestyle='--',alpha=.8);ax.set_title('Cobertura entre jogadores com minutagem',loc='left',fontweight='bold');ax.set_xlabel('% com informação comprovada')
for i,v in enumerate(p):ax.text(v+1,i,f'{v:.0f}%',va='center',fontsize=9)
ax.legend(loc='lower right',fontsize=9,facecolor='#162630',labelcolor='white',frameon=False)
ax=axs[0,1];r=[x for x in sport['results'] if x['year']==2026];n=['Histórico','Idade + função','Liga','Liga + estilo','Interações'];v=[x['ndcg5'] for x in r];ax.barh(np.arange(5),v,color=['#607b90']*3+['#38c89e','#607b90']);ax.set_yticks(np.arange(5),n);ax.invert_yaxis();ax.set_xlim(0,1.08);ax.set_title('Ranking de produção futura · NDCG@5',loc='left',fontweight='bold');ax.set_xlabel('151 atletas / 27 grupos clube × função')
for i,x in enumerate(v):ax.text(x+.01,i,f'{x:.3f}',va='center',fontsize=10)
ax=axs[1,0];v=[price['all']['within_factor_2']*100,price['prior_price_persistence']['within_factor_2']*100];ax.barh([0,1],v,color=['#e8ad50','#38c89e']);ax.set_yticks([0,1],['Perfil esportivo','Último preço conhecido']);ax.invert_yaxis();ax.set_xlim(0,107);ax.set_title('Preço estimado dentro de um fator 2',loc='left',fontweight='bold');ax.set_xlabel('536 atletas · % das previsões')
for i,x in enumerate(v):ax.text(x+1,i,f'{x:.1f}%',va='center')
ax=axs[1,1];a=price['groups']['up_to_300k'];v=[a['point_above_share']*100,a['lower_above_market']*100];ax.barh([0,1],v,color=['#e8ad50','#38c89e']);ax.set_yticks([0,1],['Estimativa > mercado','Limite inferior > mercado']);ax.invert_yaxis();ax.set_xlim(0,107);ax.set_title('Por que o “desconto” pode enganar',loc='left',fontweight='bold');ax.set_xlabel('97 atletas até €300 mil · intervalo nominal 90%')
for i,x in enumerate(v):ax.text(x+1,i,f'{x:.1f}%',va='center')
fig.text(.06,.025,'Diagnóstico experimental. NDCG avalia G+A/90 observado, não sucesso causal de contratação. Preço de mercado não é taxa de transferência.',fontsize=10,color='#a8b9c6')
fig.subplots_adjust(left=.16,right=.96,top=.87,bottom=.11)
fig.savefig(D/'halftime-auditoria-v73.png',dpi=140,facecolor=fig.get_facecolor(),bbox_inches='tight')
summary={'version':'V73 research checkpoint; V72 remains production','scope':'12 leagues, 2020–2026; sources and denominators separate','coverage2026':[{k:r[k] for k in ('league','view','active','active_market','market_active_pct','active_min_goals_assists_market')} for r in current.values()],'sport':{k:sport[k] for k in ('protocol','validation_ndcg5','selected','results','comparisons')},'price':{'all':price['all'],'baseline':price['prior_price_persistence'],'up_to_300k':price['groups']['up_to_300k']}}
(D/'validation-summary-v73.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
