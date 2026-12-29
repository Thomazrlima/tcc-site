#!/usr/bin/env node
// Lê o índice de notas e a lista de atletas exatamente como o motor os monta, sem navegador.
//   node extrair.mjs SAIDA.json [--sem-correcoes] [--fonte src/motor/motor.mjs]
// Roda o próprio código do motor até o ponto em que os dados estão prontos; nada é reimplementado.
// A saída contém dados privados: grave fora do tcc-site (ou em .halftime-cache, que o git ignora).
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {fileURLToPath,pathToFileURL} from 'node:url';
const RAIZ=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../..'),DADOS=path.resolve(process.env.HALFTIME_DADOS_DIR||path.join(RAIZ,'../tcc-dados'));
const args=process.argv.slice(2),i=args.indexOf('--fonte'),saida=path.resolve(args[0]);
const candidatas=i>=0?[args[i+1]]:['src/motor/motor.mjs','dist/app-v178.mjs','dist/app-v177.mjs'];
const fonte=candidatas.map(f=>path.resolve(RAIZ,f)).find(f=>fs.existsSync(f));if(!fonte)throw Error('Fonte do motor não encontrada');
const T=fs.mkdtempSync(path.join(os.tmpdir(),'extrair-'));
for(const d of [path.join(RAIZ,'dist'),path.join(DADOS,'dist'),...(path.dirname(fonte).endsWith('dist')?[]:[path.dirname(fonte)])])for(const f of fs.readdirSync(d)){
 const o=path.join(d,f),a=path.join(T,f);fs.rmSync(a,{force:true,recursive:true});
 if(/\.mjs$/.test(f))fs.copyFileSync(o,a);else fs.symlinkSync(o,a);
}
// Dependências externas da tela não participam dos dados.
fs.mkdirSync(path.join(T,'node_modules/dompurify'),{recursive:true});fs.writeFileSync(path.join(T,'node_modules/dompurify/index.js'),'export default {}');fs.writeFileSync(path.join(T,'node_modules/dompurify/package.json'),'{"type":"module","main":"index.js"}');
let s=fs.readFileSync(fonte,'utf8');const k=s.indexOf('const espn2026=');if(k<0)throw Error('Marcador espn2026 não encontrado');
s=s.slice(0,s.indexOf('\n',k)+1);
if(args.includes('--sem-correcoes'))s=s.replace(/installCorrecoes178\([^;]*\);/g,'').replace(/zerosCartao178\(r,/,'((r,d)=>d)(r,').replace('fotmob-ranking-v178.mjs','fotmob-ranking-v164.mjs');
s+=`
const __v=Object.values(fotmobRanking.destinations),__e={};for(const [k,c] of Object.entries(fotmobRanking.candidates))for(const f of Object.keys(c.roles))__e[k+'|'+f]=__v.map(t=>fotmobContextualScore(c,f,t)?.score??null);
const __g=rankFotmobV105(fotmobRanking,currentPlayers,{mode:'general'}),__s=new Map(__g.ranked.map(r=>[r.league+'|'+r.id,r.fotmobScore]));
globalThis.__saida={candidates:fotmobRanking.candidates,destinations:fotmobRanking.destinations,latestPhase:fotmobRanking.latestPhase,season:season139,encaixes:__e,
 rows:currentPlayers.map(r=>{const c=fotmobCandidate(fotmobRanking,r),d=statDisplay(r),m=marketRecord(r,2026,currentMarket.players,asOfHistory)||null,p=projectionFor(researchProjections,r,2026,m)||null;
 return {id:String(r.id),league:r.league,name:r.name,club:r.club,clubIds:r.clubIds,role:r.role,age:r.age,games:r.games,minutes:r.minutes,goals:r.goals,assists:r.assists,display:{games:d.games,minutes:d.minutes,goals:d.goals,assists:d.assists,scope:d.displayScope??null},
 key:c?Object.keys(fotmobRanking.candidates).find(k=>fotmobRanking.candidates[k]===c):null,score:__s.get(r.league+'|'+r.id)??null,market:m,projection:p}})};
`;
s=s.replace(/INDIVIDUAIS_DO_BUILD/g,'[]').replace(/MOTOR_COM_PACOTES/g,'false');fs.writeFileSync(path.join(T,'__extrair.mjs'),s);
for(const f of ['startup.mjs'])if(fs.existsSync(path.join(T,f)))fs.writeFileSync(path.join(T,f),fs.readFileSync(path.join(T,f),'utf8').replace(/INDIVIDUAIS_DO_BUILD/g,'[]').replace(/MOTOR_COM_PACOTES/g,'false'));
const no=new Proxy(function(){},{get:(_,p)=>p===Symbol.toPrimitive?()=>'':p==='then'?undefined:no,set:()=>true,apply:()=>no,construct:()=>no});
Object.defineProperty(globalThis,'window',{value:globalThis,configurable:true});globalThis.document=no;
// O histórico do navegador (historico.mjs) é criado já no import do motor.
Object.assign(globalThis,{history:{state:null,replaceState(){},pushState(){},back(){}},addEventListener(){},HTMLDialogElement:class{}});globalThis.localStorage={getItem:()=>null,setItem(){},removeItem(){}};globalThis.location={reload(){},search:'',hash:'',href:'http://local/'};
globalThis.fetch=async u=>{const f=path.join(T,String(u).replace(/^\.\//,'').split('?')[0]);return fs.existsSync(f)?new Response(fs.readFileSync(f)):new Response(null,{status:404})};
const avisos=[];console.warn=(...a)=>avisos.push(a.map(String).join(' '));
await import(pathToFileURL(path.join(T,'__extrair.mjs')));
fs.writeFileSync(saida,JSON.stringify(globalThis.__saida));fs.rmSync(T,{recursive:true,force:true});
const o=globalThis.__saida;console.log(JSON.stringify({fonte:path.relative(RAIZ,fonte),recortes:o.rows.length,comPreco:o.rows.filter(r=>r.market?.value>0).length,projecoes:o.rows.filter(r=>r.projection).length,notas:o.rows.filter(r=>r.score).length,completos:o.rows.filter(r=>r.score&&r.projection&&r.market?.value>0).length,indice:Object.keys(o.candidates).length,destinos:Object.keys(o.destinations).length,avisos}));
process.exit(0);
