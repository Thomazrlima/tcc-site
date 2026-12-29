// node scripts/v178/dados/test-apresentacao.mjs   (casos inventados: nenhum dado privado)
import assert from 'node:assert/strict';
import {notaDaFuncao178 as nf,projecaoNaAjuda178 as pj,forcaNoDestino178 as fd,empates178 as em,coberturaPorFuncao178 as cb,textoCobertura178 as tc,defesasNaNota178 as df} from '../../../dist/apresentacao-v178.mjs';
import {opta} from '../../../dist/role-score-v102.mjs';
const c={roles:{CF:{general:65.9},AM:{general:40.4},CM:{general:22.6}}};
let x=nf({role:'Centre-Forward'},c,42.97);assert.equal(x.principal.nota,65.9);assert.equal(x.outras.length,2);assert.ok(x.mostrar);assert.match(x.texto,/média das 3 funções/);
x=nf({role:'Centre-Forward'},{roles:{W:{general:33}}},33);assert.equal(x.principal,null);assert.match(x.texto,/Sem nota como centroavante/);
assert.equal(nf({role:'Goalkeeper'},{roles:{GK:{general:50}}},50).mostrar,false);
const o={dinheiro:v=>'€ '+v.toLocaleString('pt-BR'),data:d=>d.split('-').reverse().join('/')},p={method:'V91-H1-exploratory',targetCutoff:'2027-06-30',priorMarketDate:'2026-05-30',priorMarketEUR:250000,forecastMedianEUR:263000,lower90EUR:107000,upper90EUR:644000};
let y=pj(p,o);assert.ok(y.faixaContemValor&&y.usaDesempenho===true&&y.meses===13&&y.paragrafos.length===5);assert.ok(!/interval|calibr|90%/i.test(y.paragrafos.join(' ')));
assert.equal(pj({...p,lower90EUR:260000},o).faixaContemValor,false);assert.equal(pj(null,o),null);
const L=['BRA1','BRA2','ARG','MEX1','COL1','URU1','CLPD','ECU1','PER1','BOL1'];assert.ok(fd('BRA2',opta,L).semDesconto);assert.equal(fd('BRA1',opta,L).descontos.length,9);assert.equal(fd('BRA1',opta,L).texto,null);
assert.deepEqual(em([67.32,67.17,65.82,65.5,60]).map(z=>z.grupo),[1,1,2,2,3]);assert.equal(em([67,65.5])[1].empatado,false);assert.equal(em([null,null]).every(z=>!z.empatado),true);
assert.deepEqual(cb([{league:'BRA2',role:'Centre-Forward'},{league:'BRA2',role:'Centre-Forward',ok:1}],r=>r.ok?c:null,L).BRA2.CF,{jogadores:2,comNota:1});
assert.match(tc({elegiveis:17,comEncaixe:8,funcao:'CF'}),/^17 jogadores atendem aos filtros, 8 com encaixe calculado\. Os outros 9/);
const gk={roles:{GK:{general:50}},detail:{values:{},roles:{GK:{passes:50}}}};assert.match(df(gk).texto,/^Falta a % de defesas/);assert.match(df(gk,{savePct:75,source:'ESPN'}).texto,/75%, da ESPN/);assert.ok(!/ESPN/.test(df(gk).texto));assert.equal(df({roles:{GK:{}},detail:{values:{savePct:70},roles:{GK:{savePct:40}}}}).usada,true);assert.equal(df(c),null);
console.log('apresentação: ok');
