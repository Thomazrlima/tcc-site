import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
R=Path(__file__).resolve().parents[1]
a=json.load(open(R/'docs/club-pair-diversity-v85.json'));b=json.load(open(R/'docs/market-growth-validation-v85.json'))['reports']['2026']
rows=[r for r in a['results']if r['cap']==3000000]
names=['Centroavante','Ponta esquerda','Ponta direita','Meia central','Volante','Zagueiro','Lateral esquerdo','Lateral direito','Goleiro']
y=np.arange(len(rows));order=[100*r['differentOrder']/r['topCount']for r in rows];top=[100*(1-r['sameTop']/r['topCount'])for r in rows]
fig,axs=plt.subplots(1,2,figsize=(14,7),gridspec_kw={'width_ratios':[1.5,1]});fig.patch.set_facecolor('#f7f8fa')
ax=axs[0];ax.barh(y-.17,order,.31,label='Ordem dos 5 primeiros muda',color='#17695c');ax.barh(y+.17,top,.31,label='Primeiro colocado muda',color='#dda65b')
ax.set_yticks(y,names);ax.invert_yaxis();ax.set_xlim(0,108);ax.set_xticks([0,25,50,75,100],['0%','25%','50%','75%','100%']);ax.set_title('Encaixe por clube · teto €3 milhões',loc='left',fontweight='bold');fig.legend(*ax.get_legend_handles_labels(),loc='lower left',bbox_to_anchor=(.135,.12),ncol=2,frameon=False,fontsize=9)
for k,v in enumerate(order):ax.text(v+1,k-.17,f'{v:.0f}%',va='center',fontsize=8)
for k,v in enumerate(top):ax.text(v+1,k+.17,f'{v:.1f}%',va='center',fontsize=8)
ax=axs[1];model=['persistence','boost_market','boost_sport'];labels=['Último preço','Mercado + idade','Inclui desempenho'];v=[b[k]['median_abs_eur']/1000 for k in model];c=['#17695c','#8c9ca3','#dda65b'];ax.barh(np.arange(3),v,color=c,height=.5);ax.set_yticks(np.arange(3),labels);ax.invert_yaxis();ax.set_xlim(0,225);ax.set_xticks([0,50,100,150,200],['€0','€50 mil','€100 mil','€150 mil','€200 mil']);ax.set_title('Previsão financeira · erro mediano',loc='left',fontweight='bold')
for k,n in enumerate(v):ax.text(n+3,k,f'€{n:.0f} mil',va='center',fontsize=10)
for ax in axs:
 ax.set_facecolor('#f7f8fa');ax.spines[['top','right','left','bottom']].set_visible(False);ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True);ax.tick_params(length=0)
fig.suptitle('Halftime | O que os testes realmente mostram',x=.06,y=.96,ha='left',fontsize=20,fontweight='bold',color='#182d35')
fig.text(.06,.909,'82 clubes, 9 funções, 4 orçamentos · teste financeiro em 755 observações de 2026',fontsize=11,color='#41535c')
fig.text(.06,.055,'A personalização muda listas, mas nem sempre o primeiro atleta. O valor futuro não supera o último preço como previsão pontual.\nNão publicar projeção como “valor real” nem ajustar pesos para fabricar listas diferentes.',fontsize=10,color='#41535c')
fig.subplots_adjust(left=.135,right=.98,top=.82,bottom=.22,wspace=.38)
fig.savefig('/tmp/Halftime-Validacao-Score-Financeiro-V85.png',dpi=180,bbox_inches='tight')
