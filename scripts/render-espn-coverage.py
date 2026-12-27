import json
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
p=Path('docs/espn-core-audit.json');j=json.loads(p.read_text());rows=j['leagueEndpoints'];samples=j['samples']
W,H=1500,1630;im=Image.new('RGB',(W,H),'#101818');d=ImageDraw.Draw(im)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(n,b=False):return ImageFont.truetype(B if b else F,n)
def text(x,y,t,n=22,c='#dce8e5',b=False):d.text((x,y),str(t),font=f(n,b),fill=c)
def pill(x,y,w,t,kind):
 palette={'yes':('#244c3b','#a4f0c4'),'partial':('#493c20','#ffd780'),'no':('#442d32','#ffb9bc'),'na':('#253333','#b0c1bc')}
 bg,fg=palette[kind];d.rounded_rectangle((x,y,x+w,y+31),radius=6,fill=bg);d.text((x+w/2,y+15),t,font=f(17,True),fill=fg,anchor='mm')
labels={'bra.1':'Brasil · Série A','bra.2':'Brasil · Série B','bra.3':'Brasil · Série C','bra.4':'Brasil · Série D','arg.1':'Argentina · 1ª','arg.2':'Argentina · 2ª','chi.1':'Chile · 1ª','chi.2':'Chile · 2ª','per.1':'Peru · 1ª','per.2':'Peru · 2ª','col.1':'Colômbia · 1ª','col.2':'Colômbia · 2ª','uru.1':'Uruguai · 1ª','uru.2':'Uruguai · 2ª','ecu.1':'Equador · 1ª','ecu.2':'Equador · 2ª','bol.1':'Bolívia · 1ª','par.1':'Paraguai · 1ª','ven.1':'Venezuela · 1ª','mex.1':'México · 1ª','mex.2':'México · 2ª'}
current={'bra.1','bra.2','bra.3','bra.4','arg.1','chi.1','per.1','col.1','uru.1','ecu.1','bol.1','mex.1'}
text(48,30,'HALFTIME / AUDITORIA DE FONTES',20,'#98dfa9',True);text(48,68,'Cobertura da ESPN na América Latina',39,'#edf5f0',True)
text(48,126,'Consulta real · 26/12/2026 · clubes e amostras de elencos, não cobertura censitária',21,'#afc7be')
d.rounded_rectangle((48,177,1452,250),radius=11,fill='#23322f')
text(69,189,'14 de 21 competições',27,'#a4f0c4',True);text(69,221,'com clubes no endpoint',17,'#b3c6bd')
yes=[r for r in rows if r['clubs'] and r['league'] in current]
text(543,189,f'{len(yes)} de {len(current)} ligas do Halftime',27,'#a4f0c4',True);text(543,221,'com clubes retornados',17,'#b3c6bd')
text(1057,189,'Valor de mercado',27,'#ffd780',True);text(1057,221,'não localizado na ESPN',17,'#b3c6bd')
head=283
for x,t in [(48,'LIGA'),(405,'HALFTIME'),(560,'CLUBES'),(715,'ASSISTÊNCIAS 2026¹'),(973,'MINUTOS CORE²'),(1220,'PASSES / TOQUES²')]:text(x,head,t,17,'#a4bcb1',True)
for i,r in enumerate(rows):
 y=320+40*i
 if i%2==0:d.rounded_rectangle((42,y-3,1458,y+34),radius=5,fill='#192623')
 k=r['league'];text(50,y+4,labels.get(k,k),21,b=True)
 pill(410,y,107,'ATUAL' if k in current else 'EXTRA','yes' if k in current else 'na')
 cnt=r['clubs'];pill(565,y,104,str(cnt) if cnt is not None else 'ERRO','yes' if cnt else 'no')
 s=next((x for x in samples if x['league']==k and x['requested']==2026 and x['name']!='Sport' and x['name']!='Flamengo'),None)
 n=(s or {}).get('athletes',0);a=(s or {}).get('rosterCoverage',{}).get('goalAssists',0)
 pill(722,y,178,f'{a}/{n} ({a/n:.0%})' if n else '—','yes' if n and a/n>=.7 else 'partial' if a else 'no' if n else 'na')
 m=(s or {}).get('coreSample',{});v=m.get('minutes'); pill(976,y,175,'POSITIVO' if v and v>0 else 'ZERO' if v==0 else 'NÃO CONF.', 'yes' if v and v>0 else 'partial' if s else 'na')
 ok=all(m.get(z) is not None for z in ['totalPasses','touches']);pill(1228,y,180,'PRESENTES' if ok else 'NÃO CONF.','yes' if ok else 'partial' if s else 'na')
y=1180;text(48,y,'Histórico do Sport · cobertura de assistências no elenco',27,'#edf5f0',True)
sport=sorted([x for x in samples if x['name']=='Sport'],key=lambda x:x['requested'])
for i,s in enumerate(sport):
 x=48+i*202;n=s.get('athletes',0);a=s.get('rosterCoverage',{}).get('goalAssists',0);p=a/n if n else 0
 text(x,y+46,s['requested'],21,'#afc7be',True);d.rounded_rectangle((x,y+80,x+165,y+105),radius=4,fill='#2e3c37')
 if p:d.rounded_rectangle((x,y+80,x+165*p,y+105),radius=4,fill='#77cd98')
 text(x,y+115,f'{a}/{n} ({p:.0%})',19,'#c4e8d0',True)
text(48,1360,'¹ Percentual de atletas com o campo de assistência em UM clube-amostra, inclusive zeros explícitos.',18,'#b4c7bf')
text(48,1390,'² Core: um atleta por liga; valor positivo confirmado, não percentual de todos os atletas.',18,'#b4c7bf')
text(48,1420,'Flamengo: elenco 2010 (43/48 com estatísticas), minutos positivos confirmados desde 2015.',18,'#b4c7bf')
text(48,1450,'2005: 404. Ausência em um recorte ou time não prova ausência em toda a liga.',18,'#b4c7bf')
text(48,1500,'Fonte: site.api.espn.com (teams/roster) e sports.core.api.espn.com (athletes/statistics).',18,'#98dfa9')
text(48,1530,'Séries C/D devem continuar com CBF. Não trocar a base de valor sem uma fonte equivalente.',18,'#98dfa9')
im.save('../Halftime-ESPN-Matriz-Cobertura.png')
