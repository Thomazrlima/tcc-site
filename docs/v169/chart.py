from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,statistics
P=Path(__file__).parent;a=json.load(open(P/'bench.json'));W,H=1200,1000;im=Image.new('RGB',(W,H),'#17191d');d=ImageDraw.Draw(im);F='/usr/share/fonts/truetype/artifacts/dm-sans/DMSans_'
def f(s,b=False):return ImageFont.truetype(F+('700Bold'if b else '400Regular')+'.ttf',s)
def tx(x,y,t,s=27,c='#f9f7f3',b=False):d.text((x,y),str(t),font=f(s,b),fill=c)
def box(x,y,w,h,c):d.rounded_rectangle((x,y,x+w,y+h),14,fill=c)
logo=Image.open(P.parent/'halftime-casecards-v149/logo.png').convert('RGBA');im.paste(logo,(55,35),logo);tx(55,130,'Filtros sem espera para abrir',43,b=True);tx(55,190,'Mobile simulado • 4 Mbit/s · 150 ms · CPU 4× • mediana de 3',23,'#aeb4be')
x=[r for r in a if r['stage']=='ht168identity'];y=[r for r in a if r['stage']=='ht169filter']
for j,(key,label)in enumerate([('openMs','Abrir filtros'),('applyMs','Aplicar e calcular'),('totalActionMs','Abrir + aplicar')]):
 old=statistics.median(r[key]for r in x)/1000;new=statistics.median(r[key]for r in y)/1000;yy=270+j*195;box(55,yy,1090,175,'#24272c');tx(78,yy+12,label,29,b=True)
 for k,(v,col,ver)in enumerate([(old,'#818a98','Antes · V168'),(new,'#51c5a3','Agora · V169')]):
  y0=yy+57+k*48;tx(78,y0,ver,23,'#aeb4be');box(320,y0+9,round(650*v/12),18,col);tx(1010,y0-2,f'{v:.2f} s'.replace('.',','),25,col,True)
tx(55,886,'Abrir: −97,8%. A soma do tempo das duas ações caiu 37,8%.',27,'#51c5a3',True);tx(55,926,'O cálculo continua no motor integral; nenhuma estatística ou nota é simulada.',22,'#aeb4be');tx(55,961,'Medição de laboratório; não garante o mesmo tempo em toda rede real.',20,'#aeb4be');im.save(P/'Halftime-Filtros-Performance-V169.png')
