export const competitions=Object.freeze({
  BRA1:{name:'Brasileirão Série A',short:'Série A',country:'Brasil'},
  BRA2:{name:'Brasileirão Série B',short:'Série B',country:'Brasil'},
  ARG:{name:'Liga Profesional',short:'Argentina',country:'Argentina'},
  CLPD:{name:'Primera División',short:'Chile',country:'Chile'},
  PER1:{name:'Liga 1',short:'Liga 1',country:'Peru'}
});
export const competitionName=k=>competitions[k]?competitions[k].name+(k.startsWith('BRA')?'':' · '+competitions[k].country):String(k||'Liga não informada');
export const competitionLogo=k=>competitions[k]?'./assets/leagues/'+k+'.webp':'';
