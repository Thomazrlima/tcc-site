"""Render league/year roster census with actual denominators. Not annual-stat coverage."""
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
x=json.loads((ROOT/'docs/espn-historical-census-v62.json').read_text());rows=x['coverage']
names={'BRA1':'Brasil · A','BRA2':'Brasil · B','ARG':'Argentina','CLPD':'Chile','PER1':'Peru','MEX1':'México','COL1':'Colômbia','ECU1':'Equador','BOL1':'Bolívia','URU1':'Uruguai'}
lg=list(names);years=range(2020,2026);m={(r['league'],r['year']):r for r in rows};matrix=np.array([[100*m[l,y]['nonemptyClubs']/m[l,y]['expectedClubs']for y in years]for l in lg])
fig,ax=plt.subplots(figsize=(10.7,7.6),facecolor='#f7f9fc');fig.subplots_adjust(left=.20,right=.97,bottom=.17,top=.79)
im=ax.imshow(matrix,cmap='RdYlGn',vmin=0,vmax=100,aspect='auto')
ax.set_xticks(range(6),years,fontsize=12);ax.set_yticks(range(len(lg)),[names[l]for l in lg],fontsize=12)
ax.tick_params(length=0);ax.set_xticks(np.arange(-.5,6,1),minor=True);ax.set_yticks(np.arange(-.5,len(lg),1),minor=True);ax.grid(which='minor',color='#f7f9fc',linewidth=3);[s.set_visible(False)for s in ax.spines.values()]
for i,l in enumerate(lg):
 for j,y in enumerate(years):
  r=m[l,y];ax.text(j,i,f"{r['nonemptyClubs']}/{r['expectedClubs']}",ha='center',va='center',fontweight='bold',fontsize=12,color='white'if matrix[i,j]>78 or matrix[i,j]<20 else '#17232e')
fig.text(.06,.91,'HALFTIME  /  AUDITORIA DE COBERTURA',fontsize=11,weight='bold',color='#27655a')
fig.text(.06,.85,'Elencos históricos ESPN · 2020–2025',fontsize=22,weight='bold',color='#17232e')
fig.text(.06,.09,f"{x['nonempty']:,} de {x['totalExpected']:,} clube-temporadas com elenco encontrado ({100*x['nonempty']/x['totalExpected']:.1f}%).".replace(',','.'),fontsize=12,color='#17232e',weight='bold')
fig.text(.06,.05,'Elenco encontrado ≠ métricas anuais completas. C/D brasileiros têm pipeline CBF separado.',fontsize=10,color='#52606d')
fig.savefig('/tmp/Halftime-Cobertura-Historica-ESPN.png',dpi=160,bbox_inches='tight')
