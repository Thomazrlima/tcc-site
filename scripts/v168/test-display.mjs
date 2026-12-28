import assert from 'node:assert/strict';
import {births168} from './new/display-identity-v168-data.mjs';
import {registerDisplayClubs168,shortClub168,canonicalClubName168,profileBirth168} from './new/display-identity-v168.mjs';
import fs from 'node:fs';
const index=JSON.parse(fs.readFileSync('./new/historical-roster-index.json'));registerDisplayClubs168(index.newClubs);
assert.equal(shortClub168('16439',['16439']),'São Bernardo FC');
assert.equal(shortClub168('16439; Ceará Sporting Club',['16439','2029']),'São Bernardo FC · Ceará SC');
assert.equal(canonicalClubName168('16439; Londrina Esporte Clube (PR)'),'São Bernardo FC; Londrina Esporte Clube (PR)');
assert.equal(shortClub168('16439',[]),'São Bernardo FC');
assert.equal(shortClub168('99999999',[]),'99999999'); // don't invent unknown clubs
let neg=0;for(const [key,[cbf,dob,clubs]]of Object.entries(births168)){
 const [league,...id0]=key.split('|'),id=id0.join('|');const r={id,league,season:2026,current:true,sourceIds:['cbf:'+cbf],clubIds:clubs,dateOfBirth:null},h={league,season:2026,clubs};
 const f=profileBirth168(id,h,[r],null);assert.equal(f.dob,dob);assert.ok(f.source.endsWith('/'+cbf));
 for(const x of [{id:'bad'},{league:league==='BRA1'?'BRA2':'BRA1'},{season:2025},{current:false},{sourceIds:['cbf:fake']},{clubIds:['fake']},{dateOfBirth:'1900-01-01'}]){assert.equal(profileBirth168(id,h,[{...r,...x}],null),null);neg++}
 assert.equal(profileBirth168(id,h,[r],'1990-01-01'),null);neg++;
 assert.equal(profileBirth168(id,{...h,season:2025},[r],null),null);neg++;
 assert.equal(profileBirth168(id,{...h,clubs:['fake']},[r],null),null);neg++;
 assert.equal(profileBirth168(id,h,[r,r],null),null);neg++;
}
console.log({positive:Object.keys(births168).length,negative:neg,clubLabelTests:5});
