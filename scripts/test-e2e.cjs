/* Real-browser local regression suite; use a local Playwright Chromium. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {mkdirSync,writeFileSync}=require('fs'),assert=require('node:assert/strict');
const BASE=process.env.SCOUT_TEST_URL||'http://127.0.0.1:8891/',out=process.env.SCOUT_TEST_OUT||require('node:path').join(require('node:os').tmpdir(),'scout-v9-e2e');
mkdirSync(out,{recursive:true});
(async()=>{
const b=await chromium.launch({...(process.env.CHROMIUM_BIN?{executablePath:process.env.CHROMIUM_BIN}:{}),headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--no-zygote','--disable-gpu']});
const context=await b.newContext({viewport:{width:1440,height:980},acceptDownloads:true});
const p=await context.newPage(),errs=[],checks=[];p.on('pageerror',e=>errs.push(e.message));
const check=(name,cond)=>{assert.ok(cond,name);checks.push(name);console.log('PASS',name)};
const txt=s=>p.locator(s).innerText(),num=async s=>parseInt(await txt(s)),click=s=>p.locator(s).first().click(),shot=async name=>p.screenshot({path:out+'/'+name+'.jpg',type:'jpeg',quality:88});
const viewport=async (w,h)=>{await p.setViewportSize({width:w,height:h});check('Sem overflow '+w,await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1))};
try {
await p.goto(BASE,{waitUntil:'domcontentloaded'});await p.locator('.slot.filled').first().waitFor({timeout:30000});
check('Sport 2025 / 11 titulares observados',await p.locator('.slot.filled').count()===11);
await click('[data-slot=PE]');check('Consulta PE €300 mil tem candidatos',await p.locator('#boardResults .candidate').count()>0);
await shot('01-campo-desktop');
check('Nenhum select nativo visível',await p.locator('select:visible').count()===0);await click('#boardOrderPick');check('Seletor custom de ordenação',await p.locator('.selection-option').count()===3);await p.keyboard.press('ArrowDown');await p.keyboard.press('Enter');check('Teclado altera ordenação',await p.locator('#boardOrder').inputValue()==='gap');await click('#boardOrderPick');await p.keyboard.press('Home');await p.keyboard.press('Enter');check('Todos os candidatos no teto de €300 mil',await p.locator('#boardResults .finance-strip>div:first-child b').evaluateAll(a=>a.every(e=>Number(e.textContent.replace(/[^0-9]/g,''))<=300000)));
await click('#openFilter');check('Cinco competições e logos no modal',await p.locator('#leagueOptions img').count()===5);
await p.locator('#minutes').fill('99999');await p.keyboard.press('Escape');await p.waitForTimeout(120);await click('[data-slot=PE]');
check('Escape não aplica minutos rascunho',!(await txt('#filterSummary')).includes('99999')&&await p.locator('#boardResults .candidate').count()>0);
await click('#openFilter');await p.locator('#budget').fill('1');await click('#applyFilters');check('Teto €1 elimina candidatos linha',await p.locator('#boardResults .candidate').count()===0);
await click('[data-nav=players]');check('Teto €1 também elimina mercado',await p.locator('#marketResults tbody tr').count()===0);
await click('[data-nav=board]');await click('[data-slot=GOL]');check('Teto €1 elimina goleiros elegíveis',await p.locator('#boardResults .keeper-card').count()===0);
await click('#keepersObserved');check('Modo observado informativo identificado', (await txt('#filterSummary')).includes('não elegível')&&await p.locator('#boardResults [data-assign]').count()===0);
await click('#keepersPartial');await click('#openFilter');await p.locator('#budget').fill('300000');await click('#applyFilters');check('Goleiros parciais elegíveis existem',await p.locator('#boardResults .keeper-card').count()>1);
await shot('02-goleiros');await click('#boardResults .keeper-card [data-compare]');await p.locator('#boardResults .keeper-card [data-compare]').nth(1).click();
check('Dois goleiros selecionados',await num('#countCompare')===2);
await click('header [data-nav=compare]');check('Comparação indica recorte liga parcial',await p.getByText('Liga parcial · 2025',{exact:true}).count()===2);
check('Comparação de GK elimina indicadores ofensivos vazios',!(await txt('#comparison')).includes('Índice ofensivo'));await shot('03-compara-goleiros');
await click('#comparison [data-compare]');check('Remoção de atleta da comparação',await num('#countCompare')===1);
await click('header [data-nav=board]');await click('[data-slot=PE]');await click('#boardResults [data-profile]');
await p.locator('#profileContent .profile-grid').waitFor({timeout:30000});check('Perfil carregou histórico real',await p.locator('#profileContent .history-table tbody tr').count()>0);
check('Gráficos com logos de divisão',await p.locator('#profileContent svg image[href*="assets/leagues"]').count()>0);check('Gráficos com sumários e legenda',await p.locator('#profileContent .chart-summary').count()>=3);await shot('04-perfil-desktop');const datapoint=p.locator('#profileContent .chart-scroll [tabindex="0"]').first();await datapoint.focus();check('Ponto gráfico acessível via foco',await p.locator('#profileContent .chart-readout').first().innerText().then(t=>!t.includes('Toque ou passe')));
await shot('04b-graficos-desktop');await click('.chart-expand');check('Gráfico expandido',await p.locator('dialog.chart-dialog[open]').count()===1);await shot('05-grafico-expandido');await p.keyboard.press('Escape');
await click('#profileSeasonPick');check('Seletor de temporadas identifica divisão',await p.locator('.profile-season-option img').count()>0);
if(await p.locator('.profile-season-option').count()>1){await p.locator('.profile-season-option').last().click();check('Escolha de temporada muda recorte',await p.locator('#profileSeasonPick .season-pick-label').count()===1)}else await click('#closePicker');
await click('#backProfile');await click('#boardResults [data-assign]');const candidate=await txt('[data-slot=PE] .slot-name');await p.reload({waitUntil:'domcontentloaded'});await p.locator('[data-slot=PE] .slot-name').waitFor();
check('Candidato simulado persiste após reload',await txt('[data-slot=PE] .slot-name')===candidate);check('Comparação persiste após reload',await num('#countCompare')===1);
await click('#formationPick');check('Oito formações disponíveis',await p.locator('.formation-option').count()===8);await click('.formation-option[data-picker-value="3-5-2"]');await click('#autoFill');check('Preencher não modifica formação explícita',await txt('#formationLabel')==='3-5-2');
await click('#boardClubPick');check('Dialogo com título acessível atual',await p.locator('#pickerDialog').getAttribute('aria-labelledby')==='pickerTitle'&&await txt('#pickerTitle')==='Escolha o clube');await click('[data-pick-league=ARG]');check('Argentina: logos e clubes elegíveis',await p.locator('.club-option img').count()>20);await shot('06-clube-picker');await click('.club-option');await click('#boardYearPick');await click('.year-option[data-picker-value="2024"]');check('Troca de clube e temporada aplicada',await txt('#boardYearLabel')==='2024');
await click('header [data-nav=clubs]');check('Elenco disponível na biblioteca',await p.locator('#clubPanel').innerText().then(s=>s.length>20));await shot('07-clubes');
await click('header [data-nav=players]');await click('#marketAgePick');await click('.selection-option[data-picker-value=all]');const downloadPromise=p.waitForEvent('download');await click('#export');const download=await downloadPromise;check('Exportação CSV funciona',download.suggestedFilename().endsWith('.csv'));
await click('header [data-nav=sources]');check('Metodologia e fontes carregadas',await p.locator('#sourceCoverage tbody tr').count()===5);
await viewport(820,900);await shot('08-fontes-tablet');await click('header [data-nav=board]');check('Prancheta sem overflow tablet',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
await viewport(390,844);await click('#openFilter');check('Modal filtros cabe em 390',await p.locator('#filterDialog').evaluate(e=>e.scrollWidth<=e.clientWidth+1));await shot('09-filtros-mobile');await p.keyboard.press('Escape');await shot('09-campo-mobile');await click('header [data-nav=players]');check('Mercado sem overflow mobile',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));await shot('10-mercado-mobile');
await click('#marketRolePick');check('Posições custom agrupadas',await p.locator('.selection-option .role-category').count()>10);await click('.selection-option[data-picker-value=""]');const name=p.locator('#marketResults [data-profile]').first();if(await name.count()){await name.click();await p.locator('#profileContent .profile-grid').waitFor({timeout:30000});check('Perfil mobile sem overflow',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));check('Gráfico mobile preserva escala > 480px',await p.locator('.chart-scroll svg').first().evaluate(e=>e.getBoundingClientRect().width>=480));await shot('11-perfil-mobile');}
await click('header [data-nav=compare]');check('Comparação mobile sem overflow',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));check('Rótulo fixo na comparação',await p.locator('.compare-matrix th:first-child').first().evaluate(e=>getComputedStyle(e).position==='sticky'));await shot('12-comparacao-mobile');
await viewport(320,730);await click('header [data-nav=board]');check('Campo 320 sem overflow',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));check('Nenhum select nativo visível em mobile',await p.locator('select:visible').count()===0);check('Sem erros JS',errs.length===0);writeFileSync(out+'/results.json',JSON.stringify({passed:checks.length,checks,errors:errs},null,2));
}catch(e){await shot('FALHA').catch(()=>{});writeFileSync(out+'/results.json',JSON.stringify({passed:checks.length,checks,errors:errs,error:e.stack},null,2));throw e}finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
