export const competitions=Object.freeze({
  BRA1:{name:'Brasileirão Série A',short:'Série A',country:'Brasil'},
  BRA2:{name:'Brasileirão Série B',short:'Série B',country:'Brasil'},
  ARG:{name:'Liga Profesional',short:'Argentina',country:'Argentina'},
  CLPD:{name:'Primera División',short:'Chile',country:'Chile'},
  PER1:{name:'Liga 1',short:'Liga 1',country:'Peru'},
  BRA3:{name:'Brasileirão Série C',short:'Série C',country:'Brasil'}, BRA4:{name:'Brasileirão Série D',short:'Série D',country:'Brasil'},
  MEX1:{name:'Liga MX',short:'México',country:'México'}, COL1:{name:'Primera A',short:'Colômbia',country:'Colômbia'}, ECU1:{name:'LigaPro',short:'Equador',country:'Equador'}, BOL1:{name:'Primera División',short:'Bolívia',country:'Bolívia'}, URU1:{name:'Primera División',short:'Uruguai',country:'Uruguai'}
});
export const competitionName=k=>competitions[k]?competitions[k].name+(k.startsWith('BRA')?'':' · '+competitions[k].country):String(k||'Liga não informada');
export const competitionLogo=k=>competitions[k]?'./assets/leagues/'+k+'.webp':'';
