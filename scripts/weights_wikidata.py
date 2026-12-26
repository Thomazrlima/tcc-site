#!/usr/bin/env python3
"""Exact Transfermarkt-ID weight enrichment from Wikidata CC0 structured statements."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import collections, csv, json, sys, time, urllib.request, urllib.parse
src=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/tcc-scouting-data')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'scout-sul-site/dist')
with (src/'base.csv').open(encoding='utf-8-sig') as f:
    ids=sorted({r['transfermarkt_id'] for r in csv.DictReader(f)},key=int)
batches=[ids[i:i+275] for i in range(0,len(ids),275)]
query_url='https://query.wikidata.org/sparql'
def query(batch):
    vals=' '.join(json.dumps(x) for x in batch)
    q='SELECT DISTINCT ?tm ?item ?kg ?at WHERE { VALUES ?tm { '+vals+' } ?item wdt:P2446 ?tm; p:P2067 ?s . ?s a wikibase:BestRank; psv:P2067 ?v . ?v wikibase:quantityAmount ?kg; wikibase:quantityUnit wd:Q11570 . OPTIONAL { ?s pq:P585 ?at } }'
    url=query_url+'?'+urllib.parse.urlencode({'query':q,'format':'json'})
    req=urllib.request.Request(url,headers={'User-Agent':'ScoutSulAcademicResearch/1.0 (academic data reconciliation)','Accept':'application/sparql-results+json'})
    try:
        with urllib.request.urlopen(req,timeout=45) as f:
            return batch,json.load(f)['results']['bindings'],None
    except Exception as e: return batch,[],type(e).__name__+': '+str(e)
values=collections.defaultdict(list); errors=[]
with ThreadPoolExecutor(max_workers=3) as pool:
    for future in as_completed([pool.submit(query,batch) for batch in batches]):
        batch, rows, error=future.result()
        if error: errors.append({'ids':batch,'error':error})
        else:
            for r in rows:
                id=r['tm']['value']; kg=float(r['kg']['value']);qid=r['item']['value'].split('/')[-1]
                if not 20<=kg<=200:continue
                values[id].append({'kg':kg,'qid':qid,'date':r.get('at',{}).get('value','')[:10] or None})
        print(f'{len(batch)} IDs, {len(rows)} claims, error={error}',flush=True)
weights={}; conflicts={}
for ident,claims in values.items():
    # Reject ambiguous mappings or conflicting undated weights rather than guessing.
    qids={x['qid'] for x in claims}
    if len(qids)!=1: conflicts[ident]=claims; continue
    dated=[x for x in claims if x['date']]
    selected=[x for x in dated if x['date']==max(y['date'] for y in dated)] if dated else claims
    if len({x['kg'] for x in selected})!=1:
        conflicts[ident]=claims;continue
    # Undated claims conflicting with latest dated weight retained as alternatives; date made clear.
    chosen=selected[0]
    weights[ident]={'kg':chosen['kg'],'qid':chosen['qid'],'date':chosen['date'],'url':'https://www.wikidata.org/wiki/'+chosen['qid'],'claims':claims}
result={'manifest':{'source':'https://query.wikidata.org/','properties':{'identity':'P2446 Transfermarkt player ID','mass':'P2067 mass','date':'P585 point in time','unit':'Q11570 kilogram'},'license':'CC0 structured data','retrievedAt':datetime.now(timezone.utc).isoformat(),'totalIds':len(ids),'count':len(weights),'conflicts':len(conflicts),'failedBatches':len(errors),'unqueriedIds':sum(len(e['ids']) for e in errors),'notes':['Peso de uma declaração Wikidata, não mensuração própria ou peso necessariamente atual.', 'Somente vínculo exato pelo ID Transfermarkt, unidade quilograma e melhor rank.', 'Não imputar valores; conflitos entre pesos sem data foram excluídos.']},'players':weights,'conflicts':conflicts,'errors':errors}
(dest:=out/'weights_wikidata.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('RESULT',json.dumps(result['manifest'],ensure_ascii=False),flush=True)
