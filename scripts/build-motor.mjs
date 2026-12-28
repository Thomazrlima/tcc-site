#!/usr/bin/env node
// Gera shell-v178.mjs, engine-v178.mjs, engine-fallback-v178.mjs, startup-v178-*.json.gz e sob-demanda-v178/ em tcc-dados/dist.
//   node scripts/build-motor.mjs            gera tudo a partir de src/motor (código) e tcc-dados (dados)
//   node scripts/build-motor.mjs --fichas   idem e refaz as fichas prontas (exige playwright)
//   node scripts/build-motor.mjs --conferir falha se os arquivos versionados não forem exatamente os gerados
// HALFTIME_DADOS_DIR aponta o tcc-dados; ESBUILD_DIR, o node_modules com esbuild e dompurify.
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
import {gzipSync,gunzipSync} from 'node:zlib';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {fechar,abrir} from '../src/motor/pacote.mjs';

const RAIZ=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),DADOS=path.resolve(process.env.HALFTIME_DADOS_DIR||path.join(RAIZ,'../tcc-dados'));
const MODULOS=process.env.ESBUILD_DIR||[path.join(RAIZ,'node_modules'),'/opt/npm-tools/node_modules'].find(p=>fs.existsSync(path.join(p,'esbuild')));
if(!MODULOS)throw Error('esbuild não encontrado: npm install esbuild dompurify ou defina ESBUILD_DIR');
const esbuild=createRequire(path.join(MODULOS,'x.js'))('esbuild');
const FONTE=path.join(RAIZ,'src/motor'),PUB=path.join(RAIZ,'dist'),PRIV=path.join(DADOS,'dist'),SRC=path.join(DADOS,'src'),V='v178';
const conferir=process.argv.includes('--conferir'),diferentes=[],avisos=[];
const sha=b=>createHash('sha256').update(b).digest('hex'),json=f=>JSON.parse(fs.readFileSync(f,'utf8')),gz=b=>{const z=gzipSync(b,{level:9});z[9]=255;return z};
const garantir=(c,m)=>{if(!c)throw Error(m)};
function escrever(rel,conteudo){
 const f=path.join(PRIV,rel),b=Buffer.from(conteudo);
 if(conferir){if(!fs.existsSync(f)||!fs.readFileSync(f).equals(b))diferentes.push(rel);return}
 fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,b);
}
const achar=n=>[path.join(PRIV,n),path.join(PUB,n)].find(f=>fs.existsSync(f));

/* 1. Documentos de inicialização: os mesmos da V154, mais os dois que a V177 embutia no motor. */
const antigos=[1,2,3].map(i=>JSON.parse(gunzipSync(fs.readFileSync(path.join(PRIV,`startup-v154-${i}.json.gz`)))));
const EXTRAS=['score-recovery-v142.json','season-general-v140.json'],documentos=new Map();
for(const p of antigos)for(const [k,v] of Object.entries(p)){
 const f=achar(k);garantir(f,'Sem arquivo individual para o fallback: '+k);
 garantir(JSON.stringify(json(f))===JSON.stringify(v),'Pacote V154 diverge do arquivo individual: '+k);
 documentos.set(k,v);
}
for(const k of EXTRAS)documentos.set(k,json(achar(k)));
// Pé dominante de quem tem o dado em fonte: { right:[ids], left:[ids], both:[ids] }. O cadastro inteiro pesa 2 MB.
const pes={right:[],left:[],both:[]};for(const [id,b] of Object.entries(json(achar('biographies.json')).players))pes[b.foot]?.push(id);
escrever(`pe-dominante-${V}.json`,JSON.stringify(pes));documentos.set(`pe-dominante-${V}.json`,pes);
const INDIVIDUAIS=[...documentos.keys()];

/* 2. Literais de dados dentro dos módulos saem do JS e entram nos pacotes. */
const literais={};
function extrair(nome,texto){
 let out='',i=0,n=0;const inicio=/[=(]\s*(?=\{"|\[\{"|\[\["|\{\s*\n\s*")/g;
 for(let m;(m=inicio.exec(texto));){
  const a=m.index+m[0].length;if(a<i)continue;
  let j=a,d=0,s=false;
  for(;j<texto.length;j++){const c=texto[j];if(s){if(c==='\\')j++;else if(c==='"')s=false}else if(c==='"')s=true;else if(c==='{'||c==='[')d++;else if((c==='}'||c===']')&&!--d){j++;break}}
  const lit=texto.slice(a,j);if(lit.length<3000)continue;
  let v;try{v=JSON.parse(lit)}catch{continue}
  const linha=texto.slice(texto.lastIndexOf('\n',a)+1,a);garantir(/^(export )?const /.test(linha)&&!/=>|function/.test(linha),'Literal fora do topo do módulo: '+nome);
  const k=nome.replace('.mjs','')+(n++?'#'+n:'');literais[k]=v;
  out+=texto.slice(i,a)+'window.motor.literais['+JSON.stringify(k)+']';i=j;inicio.lastIndex=j;
 }
 return out+texto.slice(i);
}
const resolver=separar=>({name:'fontes',setup(b){
 b.onResolve({filter:/^motor:(dados|extra)$/},a=>({path:a.path.slice(6),namespace:'motor'}));
 b.onResolve({filter:/^dompurify$/},()=>({path:path.join(MODULOS,'dompurify/dist/purify.es.mjs')}));
 b.onResolve({filter:/^\.\//},a=>{if(/(engine-(fallback-)?|shell-extra-)v178/.test(a.path))return {external:true};const n=a.path.slice(2),f=[path.join(FONTE,n),path.join(PRIV,n),path.join(PUB,n)].find(x=>fs.existsSync(x));return f?{path:f}:{errors:[{text:'Módulo ausente '+n}]}});
 b.onLoad({filter:/\.mjs$/},a=>{if(!separar||a.path.startsWith(FONTE)||a.path.startsWith(MODULOS))return;return {contents:extrair(path.basename(a.path),fs.readFileSync(a.path,'utf8')),loader:'js'}});
 b.onLoad({filter:/.*/,namespace:'motor'},a=>({contents:dadosDoShell()[a.path],loader:'js'}));
}});
async function empacotar(entrada,pacotes,extra={}){
 const r=await esbuild.build({entryPoints:[path.join(FONTE,entrada)],bundle:true,format:'esm',minify:true,write:false,target:'es2022',legalComments:'eof',charset:'utf8',plugins:[resolver(pacotes)],absWorkingDir:RAIZ,...extra});
 return Buffer.from(r.outputFiles[0].contents);
}
const comBusca=(pacotes,lista)=>({define:{fetch:'buscar',MOTOR_COM_PACOTES:String(pacotes),INDIVIDUAIS_DO_BUILD:JSON.stringify(lista)},inject:[path.join(FONTE,'injetar.mjs')]});
const motor=await empacotar('motor.mjs',true,comBusca(true,[]));
const reserva=await empacotar('motor.mjs',false,comBusca(false,INDIVIDUAIS));

/* 3. Três pacotes de tamanho parecido; cada documento é conferido na ida e na volta. */
// O esbuild lê os módulos em paralelo: ordenar mantém o pacote idêntico a cada execução.
documentos.set('literais',Object.fromEntries(Object.keys(literais).sort().map(k=>[k,literais[k]])));
const pesos=[...documentos].map(([k,v])=>{
 const puro=JSON.stringify(v),f=k==='literais'?v:fechar(v),t=JSON.stringify(f);
 const volta=JSON.stringify(k==='literais'?JSON.parse(t):abrir(JSON.parse(t)));garantir(volta===puro,'Empacotamento alterou '+k);
 const colunas=gzipSync(t).length<gzipSync(puro).length;return {k,t:colunas?t:puro,z:Math.min(gzipSync(t).length,gzipSync(puro).length)};
}).sort((a,b)=>b.z-a.z);
const grupos=[0,1,2].map(()=>({z:0,itens:[]}));
for(const p of pesos){const g=grupos.reduce((a,b)=>b.z<a.z?b:a);g.itens.push(p);g.z+=p.z}
const PACOTES={};
grupos.forEach((g,i)=>{const nome=`startup-${V}-${i+1}.json.gz`,b=gz('{'+g.itens.map(p=>JSON.stringify(p.k)+':'+p.t).join(',')+'}');escrever(nome,b);PACOTES[nome]=sha(b)});

/* 4. Cópias gzip do que a ficha busca sob demanda. O original continua sendo a volta segura. */
const sob=[...fs.readdirSync(path.join(PRIV,'historical-rosters')).map(f=>'historical-rosters/'+f),...fs.readdirSync(path.join(PRIV,'athlete-details-v133')).map(f=>'athlete-details-v133/'+f),
 ...fs.readdirSync(PRIV).filter(f=>/^fotmob-profile-[a-z0-9]+-v115\.json$/.test(f)),...fs.readdirSync(PUB).filter(f=>/^fotmob-profile-[a-z0-9]+-v115\.json$/.test(f)),'player-history-2026.json','auf-identity-reconciliation-v117.json','historical-display-names-v117.json','player-style.json'].filter(f=>f.endsWith('.json'));
const somaSob=createHash('sha256');let bytesSob=0;
for(const f of [...new Set(sob)].sort()){const b=gz(JSON.stringify(json(achar(f))));somaSob.update(f).update(b);bytesSob+=b.length;escrever(`sob-demanda-${V}/${f}.gz`,b)}

/* 5. Shell com telas, busca e a lista de fichas prontas que correspondem exatamente a este motor. */
const versao=sha(motor+JSON.stringify(PACOTES)+somaSob.digest('hex'));
const semOcultar=o=>JSON.parse(JSON.stringify(o).replaceAll(' style=\\"visibility: hidden;\\"',''));
const telas=semOcultar(json(path.join(SRC,'shell-telas-v178.json'))),busca=semOcultar(json(path.join(SRC,'shell-busca-v178.json')));
function dadosDoShell(){
 const f=path.join(SRC,`fichas-${V}.json`),i=fs.existsSync(f)?json(f):null,ok=i?.versao===versao;
 if(!ok)avisos.push('Fichas prontas ausentes ou de outro motor: o shell usará skeletons. Rode com --fichas.');
 const b64=v=>JSON.stringify(gz(JSON.stringify(v)).toString('base64'));
 const {views:{board,...outras},saved}=telas;
 return {dados:`export const BUILD=${JSON.stringify(V+'-'+versao)},PACOTES=${JSON.stringify(PACOTES)},FICHAS=new Set(${JSON.stringify(ok?i.chaves:[])}),PRANCHETA=${b64(board)},SALVO=${JSON.stringify(saved)};`,extra:`export const TELAS=${b64(outras)},BUSCA=${b64(busca)};`};
}
escrever(`engine-${V}.mjs`,motor);escrever(`engine-fallback-${V}.mjs`,reserva);
const gerarShell=async()=>{const s=await empacotar('shell.js',false);escrever(`shell-${V}.mjs`,s);escrever(`shell-extra-${V}.mjs`,await empacotar('extra.js',false));return s};
let shell=await gerarShell();
if(process.argv.includes('--fichas')){
 execFileSync('python3',[path.join(RAIZ,'scripts/gerar-fichas.py'),versao],{stdio:'inherit',env:{...process.env,HALFTIME_DADOS_DIR:DADOS}});
 avisos.length=0;shell=await gerarShell();
}
const kb=n=>(n/1024).toFixed(0)+' KB';
console.log(`motor ${kb(motor.length)} · reserva ${kb(reserva.length)} · shell ${kb(shell.length)} · pacotes ${grupos.map(g=>kb(g.z)).join(' + ')} · ${Object.keys(literais).length} literais · sob demanda ${kb(bytesSob)}`);
for(const a of new Set(avisos))console.warn('Aviso: '+a);
if(diferentes.length){console.error('Diferem do gerado: '+diferentes.slice(0,20).join(', '));process.exit(1)}
