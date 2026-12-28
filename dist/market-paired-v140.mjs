import * as base from './market-paired136.mjs';
import {applyScoutCase} from './market-scout-v140.mjs';
export {projectionIndex,projectionFor,missingPriceIndex,applyNewPrice} from './market-paired136.mjs';
export function applyFreshMarket(r,i,m,h){return applyScoutCase(base.applyFreshMarket(r,i,m,h),m,h)}
