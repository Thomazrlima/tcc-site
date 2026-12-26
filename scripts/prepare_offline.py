"""Unpack versioned derived JSON and verified reference images for a local run."""
from pathlib import Path
import gzip,shutil,zipfile
root=Path(__file__).resolve().parent.parent/'dist'
for first in root.glob('*.json.gz.part00'):
 target=first.with_name(first.name.removesuffix('.part00'))
 with target.open('wb') as out:
  for part in sorted(root.glob(target.name+'.part*')):
   with part.open('rb') as src:shutil.copyfileobj(src,out)
for p in root.glob('*.json.gz'):
 with gzip.open(p,'rb') as r, open(p.with_suffix(''),'wb') as w:shutil.copyfileobj(r,w)
asset=root/'assets'/'verified-assets.zip'
if asset.exists():
 with zipfile.ZipFile(asset) as z:
  for member in z.infolist():
   dest=(asset.parent/member.filename).resolve()
   if not dest.is_relative_to(asset.parent.resolve()):raise ValueError('Invalid archive path')
   if not member.is_dir():
    dest.parent.mkdir(parents=True,exist_ok=True)
    with z.open(member) as src,dest.open('wb') as out:shutil.copyfileobj(src,out)
print('Derived files prepared. Run python -m http.server 8080 --directory dist')
