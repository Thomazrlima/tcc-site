"""Render coverage percentages from one selected source view per league/year.
A view is a denominator, not a claim of full population; never combine rows across sources.
"""
import csv,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
p=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((p/'docs/data-coverage-matrix-v77.csv').open()))
L=['BRA1','BRA2','BRA3','BRA4','ARG','CLPD','PER1','MEX1','COL1','ECU1','BOL1','URU1']
names=['Brasil A','Brasil B','Brasil C','Brasil D','Argentina','Chile','Peru','México','Colômbia','Equador','Bolívia','Uruguai']
Y=list(range(2020,2027));selected={}
for l in L:
 for y in Y:
  cand=[r for r in rows if r['league']==l and int(r['year'])==y]
  if not cand:continue
  if y==2026 and l in ['BRA1','BRA2']:v=next((r for r in cand if r['view']=='current_CBF_ESPN_cohort'),None)
  elif y<2026 and l in ['BRA1','BRA2','ARG','CLPD','PER1']:v=next((r for r in cand if r['view']=='original_TCC'),None)
  else:v=next((r for r in cand if r['source']=='ESPN' and 'partidas verificadas' in r['scope']),None)or next((r for r in cand if r['view']=='primary'),None)
  if v is None:v=next((r for r in cand if r['view']=='primary'),None)
  if v:selected[l,y]=v
def arr(key):
 a=np.full((len(L),len(Y)),np.nan)
 for i,l in enumerate(L):
  for j,y in enumerate(Y):
   r=selected.get((l,y));a[i,j]=100*int(r[key])/int(r['active']) if r and int(r['active']) else np.nan
 return a
def panel(ax,a,title,key):
 cmap=LinearSegmentedColormap.from_list('t',['#8a3249','#e7cf9b','#75b9a1','#17695c']);cmap.set_bad('#e7e9ed')
 ax.imshow(a,vmin=0,vmax=100,cmap=cmap,aspect='auto');ax.set_title(title,loc='left',fontsize=13,fontweight='bold',pad=12)
 ax.set_xticks(range(len(Y)),Y);ax.set_yticks(range(len(L)),names)
 for i in range(len(L)):
  for j in range(len(Y)):
   x=a[i,j];r=selected.get((L[i],Y[j]));color='white' if np.isfinite(x) and (x<17 or x>83)else '#17222f';label='—' if not np.isfinite(x) else (f'{x:.1f}%' if 0<x<10 else f'{x:.0f}%');ax.text(j,i-.10,label,ha='center',va='center',fontsize=8.7,color=color,fontweight='bold');ax.text(j,i+.19,f'{r[key]}/{r["active"]}' if r and int(r['active']) else '',ha='center',va='center',fontsize=6.7,color=color)
 ax.tick_params(length=0);ax.set_xticks(np.arange(-.5,len(Y),1),minor=True);ax.set_yticks(np.arange(-.5,len(L),1),minor=True);ax.grid(which='minor',color='white',lw=1);ax.tick_params(which='minor',length=0)
 for s in ax.spines.values():s.set_visible(False)
fig,axs=plt.subplots(1,2,figsize=(15.8,8.2));fig.patch.set_facecolor('#f7f8fa')
panel(axs[0],arr('active_minutes'),'Minutagem conhecida','active_minutes');panel(axs[1],arr('active_market'),'Avaliação de mercado datada','active_market')
fig.suptitle('Halftime | Cobertura das bases por liga e ano',x=.06,y=.96,ha='left',fontsize=22,fontweight='bold',color='#182d35')
fig.text(.06,.91,'Percentual de observações ativas com o campo conhecido. Uma fonte por liga/ano, sem somar recortes.',fontsize=11,color='#41535c')
fig.text(.06,.065,'Não mede a cobertura de todo o elenco ou campeonato. Fontes parciais (fases/súmulas) e a amostra histórica original não são temporadas integrais.\nA ausência de preço não equivale a €0. Denominadores e escopos individuais: matriz auditada V82.',fontsize=10,color='#41535c')
fig.subplots_adjust(left=.105,right=.98,top=.85,bottom=.14,wspace=.27)
fig.savefig('/tmp/Halftime-Cobertura-2020-2026-V82.png',dpi=180,bbox_inches='tight',facecolor=fig.get_facecolor())
