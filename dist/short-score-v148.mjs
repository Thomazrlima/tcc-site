import {shortData} from './short-score-v148-data.mjs';
export function installShortScore(index,overlay){if(overlay?.version!=='V129')return;
 for(const[k,c]of Object.entries(shortData))if(!index.candidates[k]&&!overlay.candidates[k]&&k===c.phase.split('-')[0]+'|'+c.canonicalId+'|'+c.canonicalClubId&&c.identitySha256&&c.minutes>=(c.lowerExposure===true?300:450)&&c.minutes<600&&c.shortExposure&&c.provisional&&Number.isFinite(c.general)){index.candidates[k]=c;overlay.candidates[k]=c;}
}
