import * as base from './market-paired-v142.mjs';
import {verifiedRepairProjection} from './role-repair-v144.mjs';
export {missingPriceIndex,applyNewPrice,projectionIndex,applyFreshMarket} from './market-paired-v142.mjs';
export function projectionFor(idx,r,year,ref){return verifiedRepairProjection(r,year,ref)??base.projectionFor(idx,r,year,ref)}
