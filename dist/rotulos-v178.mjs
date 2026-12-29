// Rótulos de apresentação. Não altera dados, chaves nem valores usados em cálculo.
const paises={Algeria:'Argélia',Angola:'Angola',Argentina:'Argentina',Armenia:'Armênia',Australia:'Austrália',Austria:'Áustria',Belarus:'Belarus',Belgium:'Bélgica',Bolivia:'Bolívia','Bosnia-Herzegovina':'Bósnia e Herzegovina',Brazil:'Brasil',Bulgaria:'Bulgária',Cameroon:'Camarões',Canada:'Canadá','Cape Verde':'Cabo Verde','Cape Verde Islands':'Cabo Verde',Chile:'Chile',China:'China',Colombia:'Colômbia',Congo:'Congo','Costa Rica':'Costa Rica',"Cote d'Ivoire":'Costa do Marfim',Croatia:'Croácia',Cuba:'Cuba',Curacao:'Curaçao',Cyprus:'Chipre','Czech Republic':'Tchéquia',Denmark:'Dinamarca','Dominican Republic':'República Dominicana','DR Congo':'RD Congo',Ecuador:'Equador',Egypt:'Egito','El Salvador':'El Salvador',England:'Inglaterra','Equatorial Guinea':'Guiné Equatorial',Finland:'Finlândia',France:'França',Gabon:'Gabão',Germany:'Alemanha',Ghana:'Gana',Greece:'Grécia',Guatemala:'Guatemala',Guinea:'Guiné','Guinea-Bissau':'Guiné-Bissau',Guyana:'Guiana',Haiti:'Haiti',Honduras:'Honduras',Hungary:'Hungria',Iran:'Irã',Iraq:'Iraque',Ireland:'Irlanda',Israel:'Israel',Italy:'Itália',Jamaica:'Jamaica',Japan:'Japão','Korea, South':'Coreia do Sul','South Korea':'Coreia do Sul',Lebanon:'Líbano',Malaysia:'Malásia',Mali:'Mali',Mexico:'México',Moldova:'Moldávia',Monaco:'Mônaco',Morocco:'Marrocos',Mozambique:'Moçambique',Netherlands:'Países Baixos',Nicaragua:'Nicarágua',Nigeria:'Nigéria',Norway:'Noruega',Palestine:'Palestina',Panama:'Panamá',Paraguay:'Paraguai',Peru:'Peru',Poland:'Polônia',Portugal:'Portugal','Puerto Rico':'Porto Rico',Qatar:'Catar',Romania:'Romênia',Russia:'Rússia','Réunion':'Reunião','Sao Tome and Principe':'São Tomé e Príncipe',Scotland:'Escócia',Senegal:'Senegal',Serbia:'Sérvia',Slovakia:'Eslováquia',Slovenia:'Eslovênia','South Africa':'África do Sul',Spain:'Espanha',Suriname:'Suriname',Sweden:'Suécia',Switzerland:'Suíça',Syria:'Síria',Togo:'Togo','Trinidad and Tobago':'Trinidad e Tobago',Tunisia:'Tunísia',Turkey:'Turquia','Türkiye':'Turquia',Ukraine:'Ucrânia','United Arab Emirates':'Emirados Árabes Unidos','United States':'Estados Unidos',USA:'Estados Unidos',Uruguay:'Uruguai',Venezuela:'Venezuela',Wales:'País de Gales'};
const setores={goleiro:'Goleiro',defensor:'Defesa','meio-campista':'Meio-campo',atacante:'Ataque'};
const campos={dateOfBirth:'nascimento',height:'altura',weight:'peso',foot:'pé dominante',countryOfBirth:'país de nascimento',nationality:'nacionalidade',photo:'foto'};
const dono=(o,k)=>Object.hasOwn(o,k)?o[k]:null;
/** "Brazil  Italy" → "Brasil / Itália"; nome sem tradução aparece como veio. */
export const paisPt=v=>typeof v==='string'&&v.trim()?v.trim().split(/\s{2,}|\u00a0+/).filter(Boolean).map(x=>dono(paises,x)??x).join(' / '):v;
/** Setor (macroposição) por extenso; usado só quando não há função específica. */
export const setorNome=v=>v?dono(setores,v)??String(v).charAt(0).toUpperCase()+String(v).slice(1):v;
export const campoPt=k=>dono(campos,k)??k;
/** "COL1-C" → "Primera A · Colômbia · Clausura". */
export const faseNome=(fase,nomeLiga)=>{const [liga,parte]=String(fase??'').split('-');return nomeLiga(liga)+(parte==='C'?' · Clausura':parte==='A'?' · Apertura':'')};
/** Textos técnicos de procedência em inglês ou com jargão, sem perder a data da cópia. */
export function fontePt(v){
 const s=String(v??'');
 if(/^Transfermarkt/.test(s)){
  const d=s.match(/(?:frozen|pinned) (\d{4})-(\d\d)-(\d\d)/);
  if(d)return 'Transfermarkt · avaliação datada (cópia de '+d[3]+'/'+d[2]+'/'+d[1]+')';
  if(/via dcaribou · snapshot julho\/2026/.test(s))return 'Transfermarkt · avaliação datada (cópia de jul/2026)';
  if(/indexed primary profile|perfil público indexado|perfil jogador/.test(s))return 'Transfermarkt · perfil do jogador';
 }
 return s||'—';
}
export const contagem=(n,um,varios)=>n+' '+(n===1?um:varios);
/** Percentil em linguagem de futebol: 90 → "melhor que 90%". */
export const melhorQue=x=>!Number.isFinite(x)?'—':x<1?'entre os últimos':'melhor que '+Math.min(99,Math.round(x))+'%';
/** O mesmo para medidas em que ter mais não é ser melhor (faltas, gols sofridos, números do clube). */
export const maisQue=x=>!Number.isFinite(x)?'—':x<1?'entre os menores':'mais que '+Math.min(99,Math.round(x))+'%';
