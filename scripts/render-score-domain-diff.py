import json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
d=json.load(open('docs/audit-score-domains-2025.json'))['out'];W,H=1500,1550
img=Image.new('RGB',(W,H),'#101818');p=ImageDraw.Draw(img)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text(x,y,s,n=22,c='#e6efeb',b=False):p.text((x,y),str(s),font=ImageFont.truetype(B if b else F,n),fill=c)
clubs={'8718':'Sport','614':'Flamengo','189':'Boca Juniors'};roles={'Centre-Forward':'Centroavante','Left Winger':'Ponta esquerda','Central Midfield':'Meia central','Defensive Midfield':'Volante','Centre-Back':'Zagueiro'}
text(48,30,'HALFTIME / AUDITORIA DO SCORE',19,'#9fdab8',True);text(48,66,'O que muda com domínios de atributos?',39,b=True);text(48,119,'Reprodução 2025 · candidatos da própria liga, 18–35 anos, ≥900 min, sem teto adicional',20,'#afc4bb')
p.rounded_rectangle((48,175,80,194),5,fill='#c4864e');text(90,173,'Score anterior · cobertura ≥70% + essenciais',18)
p.rounded_rectangle((650,175,682,194),5,fill='#88d5a7');text(692,173,'Novo baseline · todos os domínios completos',18)
text(50,224,'CLUBE / FUNÇÃO',17,'#9eb4aa',True);text(406,224,'ELEGÍVEIS',17,'#9eb4aa',True);text(560,224,'NOTA DISPONÍVEL (% DO GRUPO)',17,'#9eb4aa',True);text(1225,224,'INTERSEÇÃO TOP 10',17,'#9eb4aa',True)
for i,x in enumerate(d):
 y=260+53*i
 if i%5==0:p.rounded_rectangle((37,y-8,1460,y+46),7,fill='#22332d')
 text(50,y+1,clubs[x['club']]+' · '+roles[x['role']],19,b=i%5==0);text(442,y+4,x['eligible'],21,b=True)
 n=x['eligible']; old=x['oldSufficient']; new=x['domainComplete'];barw=540
 for dy,v,col in [(0,old,'#c4864e'),(23,new,'#88d5a7')]:
  p.rounded_rectangle((560,y+dy,560+barw,y+dy+15),radius=3,fill='#2b3835')
  if v:p.rounded_rectangle((560,y+dy,560+barw*v/n,y+dy+15),radius=3,fill=col)
  text(1110,y+dy-4,f'{v}/{n}',17,c=col,b=True)
 j=x['oldAgreement'];text(1255,y+6,f'{j:.0%}' if j is not None else '—',23,'#c8d9d1',True)
y=1080;text(48,y,'Exemplo · centroavantes do Flamengo',27,b=True)
x=next(q for q in d if q['club']=='614' and q['role']=='Centre-Forward')
for off,title,top,key in [(0,'NOTA ANTERIOR (LIMITE INFERIOR)',x['oldTop10'],'lower'),(710,'BASELINE POR DOMÍNIOS (COMPLETO)',x['baselineTop10'],'score')]:
 text(48+off,y+48,title,18,'#afc4bb',True)
 for i,r in enumerate(top[:5]):
  yy=y+80+36*i;text(48+off,yy,f'{i+1}. {r["name"]}',20);text(570+off,yy,f'{r[key]:.1f}',20,'#88d5a7' if off else '#c4864e',True)
text(48,1410,'Interseção = Jaccard entre listas de até dez nomes. Não é precisão nem ganho de desempenho.',18,'#b9c9c3')
text(48,1440,'O novo baseline exige cobertura comparável e elimina alguns scores que escondiam dados faltantes.',18,'#b9c9c3')
text(48,1470,'Pesos iguais entre domínios são ponto de partida; variação contextual será validada prospectivamente.',18,'#9fdab8')
img.save('../Halftime-Score-Diff-2025.png')
