import * as base from './market-paired-v144.mjs';
import {marketRecord} from './market-period.mjs';
export {projectionIndex,missingPriceIndex,applyNewPrice} from './market-paired-v144.mjs';
const cases=[{"id":"550178","tmId":"550178","league":"BRA1","name":"Bruno Tubarão","club":"Associação Chapecoense de Futebol","sourceIds":["cbf:308190"],"clubIds":["17776"],"dob":"1995-03-05","age":31,"value":400000,"date":"2026-05-27","sourceUrl":"https://www.transfermarkt.com.br/bruno-tubarao/profil/spieler/550178","old":{"date":"2025-06-05","value":400000},"minutes":587,"games":9,"goals":0,"identitySha256":"7edce638f021ed525048178ce088e6adddf7194fb6639dbc8a7d72525250b857","fmId":"979414","forecast":{"id":"550178","tmId":"550178","league":"BRA1","age":31,"originYear":2026,"isMulti":false,"targetCutoff":"2027-06-30","priorMarketDate":"2026-05-27","priorMarketEUR":400000,"forecastMedianEUR":363000,"lower90EUR":192000,"upper90EUR":688000,"method":"H1-2027-reduced-market-age-partial-pooling","sourceUrl":"https://www.transfermarkt.com.br/bruno-tubarao/profil/spieler/550178"}},{"id":"866884","tmId":"866884","league":"BRA2","name":"Pedro Victor Martins","club":"Sport Club do Recife","sourceIds":["cbf:501375"],"clubIds":["8718"],"dob":"2000-06-28","age":26,"value":400000,"date":"2026-05-19","sourceUrl":"https://www.transfermarkt.com/pedro-martins/profil/spieler/866884","old":{"date":"2026-05-19","value":400000},"minutes":476,"games":15,"goals":0,"identitySha256":"db88658ac6e63437de7ad1d66fe3231812f0f98fd392887761653e3879c2a189","fmId":"1269872","forecast":{"id":"866884","tmId":"866884","league":"BRA2","age":26,"originYear":2026,"isMulti":false,"targetCutoff":"2027-06-30","priorMarketDate":"2026-05-19","priorMarketEUR":400000,"forecastMedianEUR":394000,"lower90EUR":208000,"upper90EUR":746000,"method":"H1-2027-reduced-market-age-partial-pooling","sourceUrl":"https://www.transfermarkt.com/pedro-martins/profil/spieler/866884"}}];
const lookup=r=>cases.find(x=>r.season===2026&&r.current&&String(r.id)===x.id&&r.league===x.league&&r.name===x.name&&r.club===x.club&&r.age===x.age&&r.games===x.games&&r.minutes===x.minutes&&r.goals===x.goals&&r.clubIds?.length===1&&x.clubIds.every(k=>r.clubIds.includes(k))&&x.sourceIds.every(k=>r.sourceIds?.includes(k))&&(!r.dateOfBirth||r.dateOfBirth===x.dob)&&(!r.canonicalTmId||String(r.canonicalTmId)===x.tmId));
export function applyFreshMarket(r,idx,m,h){
 r=base.applyFreshMarket(r,idx,m,h);const x=lookup(r);if(!x)return r;
 const old=marketRecord(r,2026,m,h);
 if(old?.date!==x.old.date||old.value!==x.old.value||h[r.id]?.some(z=>z.date===x.date&&(z.conflict||z.value!==x.value)))return r;
 const ref={date:x.date,value:x.value,sourceUrl:x.sourceUrl,transfermarktId:x.tmId,source:'Transfermarkt · avaliação datada e identidade CBF/FotMob verificada',referenceYear:2026,carriedForward:false};
 const history=[...(h[r.id]||[]).filter(v=>v.date!==ref.date),...(old.date!==ref.date?[old]:[]),ref];
 const confirmed=marketRecord(r,2026,{[r.id]:ref},{[r.id]:history});if(confirmed?.date!==ref.date||confirmed?.value!==ref.value)return r;
 h[r.id]=history;m[r.id]=ref;
 return {...r,canonicalTmId:x.tmId,dateOfBirth:x.dob,marketReference:ref,value:ref.value,valuationDate:ref.date,valuationSource:ref.source};
}
export function projectionFor(idx,r,y,ref){
 const p=base.projectionFor(idx,r,y,ref);if(p)return p;
 const x=lookup(r);if(+y!==2026||!x||String(r.canonicalTmId)!==x.tmId||ref?.date!==x.date||ref.value!==x.value||!ref.sourceUrl?.includes('/spieler/'+x.tmId))return null;
 return {...x.forecast,changePct:100*(x.forecast.forecastMedianEUR/x.value-1)};
}
