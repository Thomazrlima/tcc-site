# Render all default candidates in score order before ID deduplication.
# Filter by aliases before deduplication exactly as currentCandidateRows does.
p.route('**/app-v140.mjs',lambda route:route.fulfill(content_type='text/javascript',body=(root/'app-v140.mjs').read_text().replace('let res=distinctClubCandidates([...f.ranked,...f.unscored])','let res=([...f.ranked,...f.unscored])').replace('state.marketResults=rs;', 'state.marketResults=rs;window.keys=rs.map(r=>[String(r.id),[r.name,...(r.identityAliases||[])].map(normName)]);').replace('rs.slice(0,state.marketLimit)','rs')))
p.reload(wait_until='commit')
p.wait_for_selector('#boardResults button')
p.click('[data-nav=players]')
p.wait_for_selector('#marketResults tbody tr')
rows=p.evaluate("""()=>{let tr=marketResults.querySelectorAll('tbody tr'),cards=marketResults.querySelector('.market-cards').children;
return window.keys.map(([id,names],i)=>[id,names,tr[i].outerHTML,cards[i].outerHTML])}""")
assert len(set(r[0] for r in rows))==expectedCount
(root/'search-fast.json.gz').write_bytes(gzip.compress(json.dumps(rows,ensure_ascii=False).encode(),mtime=0))
