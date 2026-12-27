"""Normalize official CBF crest rasters: remove only border-connected neutral white.
Keep enclosed white details, provenance and an audit of transparency."""
import json,io,hashlib,urllib.request,collections,concurrent.futures as cf
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'dist/current-club-catalog-2026.json'
x=json.loads(P.read_text())
out=ROOT/'dist/assets/cbf-crests';out.mkdir(parents=True,exist_ok=True)
def normalize(item):
 key,c=item
 url=c.get('logoOriginal') or c['logo']
 req=urllib.request.Request(url,headers={'User-Agent':'Halftime academic metadata'})
 with urllib.request.urlopen(req,timeout=25) as f: raw=f.read()
 im=Image.open(io.BytesIO(raw)).convert('RGBA');w,h=im.size;px=im.load()
 visited=bytearray(w*h);q=collections.deque()
 def add(a,b):
  if not (0<=a<w and 0<=b<h):return
  i=b*w+a
  if visited[i]:return
  visited[i]=1
  r,g,bl,al=px[a,b]
  if al==0 or (min(r,g,bl)>=235 and max(r,g,bl)-min(r,g,bl)<=18):
   q.append((a,b))
 for a in range(w):add(a,0);add(a,h-1)
 for b in range(h):add(0,b);add(w-1,b)
 n=0
 while q:
  a,b=q.popleft();px[a,b]=(255,255,255,0);n+=1
  add(a-1,b);add(a+1,b);add(a,b-1);add(a,b+1)
 box=im.getbbox()
 if not box:raise ValueError(f'empty crest {key}')
 im=im.crop(box);im.thumbnail((116,116),Image.Resampling.LANCZOS)
 canvas=Image.new('RGBA',(128,128),(0,0,0,0));canvas.alpha_composite(im,((128-im.width)//2,(128-im.height)//2))
 path=out/(str(c['cbfClubId'])+'.png');canvas.save(path,optimize=True)
 return key,{'source':url,'file':'./assets/cbf-crests/'+path.name,'originalSize':[w,h],'sourceBytes':len(raw),'removedPixels':n,'transparentPixels':canvas.getchannel('A').histogram()[0],'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
rows={};targets=[(k,c) for k,c in x['clubs'].items() if c.get('source')=='CBF' and c.get('cbfClubId')]
with cf.ThreadPoolExecutor(max_workers=6) as ex:
 for key,a in ex.map(normalize,targets):
  rows[key]=a;x['clubs'][key].update(logo=a['file'],logoOriginal=a['source'])
assert len(rows)==116 and all(v['transparentPixels']>0 for v in rows.values())
P.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/cbf-crests-alpha-v57.json').write_text(json.dumps({'count':len(rows),'method':'border-connected neutral-white removal; preserve enclosed white; 128px RGBA','rows':rows},ensure_ascii=False,indent=2)+'\n')
print('PNG RGBA',len(rows),'source white removed',sum(a['removedPixels']>0 for a in rows.values()))
