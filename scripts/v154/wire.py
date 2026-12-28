import gzip,json,re,hashlib,pathlib
root=pathlib.Path('new')
names=['role-repair-v144','neutral-score-v145','short-score-v148','role-calibration-v150','residual-v151','finance-recovery-v152','espn-role-bridge-v153']
data={}
for source in names:
 p=root/(source+'-data.mjs');m=re.fullmatch(r'export const (\w+)=(.*?);?\s*',p.read_text(),re.S)
 data[m[1]]=json.loads(m[2])
wire=gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),compresslevel=9,mtime=0)
(root/'engine-data-v154.json.gz').write_bytes(wire)
assert json.loads(gzip.decompress(wire))==data
print(len(wire),hashlib.sha256(wire).hexdigest())
