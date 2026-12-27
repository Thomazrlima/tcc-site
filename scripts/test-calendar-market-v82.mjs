import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const b=JSON.parse(fs.readFileSync(new URL('../dist/biographies.json',import.meta.url))).players;
test('historical profile market dates always match display year',()=>{
 const history=Object.values(b).flatMap(p=>p.history);
 assert.equal(history.filter(h=>h.valuationDate&&!h.valuationDate.startsWith(String(h.season)+'-')).length,0);
 assert.equal(history.filter(h=>h.calendarMarketCorrected&&h.value!=null).length,388);
 assert.equal(history.filter(h=>h.calendarMarketCorrected&&h.value==null).length,38);
 assert(history.filter(h=>h.calendarMarketCorrected&&h.value==null).every(h=>h.valuationDate==null));
});
