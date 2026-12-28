// "sem limite" como orçamento, para a etiqueta de teto poder ser removida. O resto é o formato de sempre.
import {parseBudget as ler,formatBudget as escrever,presets} from '../../dist/budget-format.mjs';
export {presets};
export const SEM_LIMITE=1e9;
export const parseBudget=x=>typeof x==='string'&&/^\s*sem (limite|teto)\s*$/i.test(x)?SEM_LIMITE:ler(x);
export const formatBudget=x=>{const n=parseBudget(x);return n!==null&&n>=SEM_LIMITE?'sem limite':escrever(x)};
