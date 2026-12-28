import {residual} from './residual-v151-data.mjs';
export function installResidual(index,overlay){if(overlay?.version!=='V129')return;for(const[k,c] of Object.entries(residual)){
 if(index.candidates[k]||overlay.candidates[k]||k!==c.phase+'|'+c.canonicalId+'|'+c.canonicalClubId||!c.identitySha256||!Number.isFinite(c.general)||c.minutes<(c.lowerExposure?300:c.shortExposure?450:600))continue;
 index.candidates[k]=c;overlay.candidates[k]=c;
}}
