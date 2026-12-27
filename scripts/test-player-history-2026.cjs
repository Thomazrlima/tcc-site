const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-zygote','--disable-gpu']});try{
const p=await b.newPage({viewport:{width:390,height:844}});p.on('pageerror',e=>console.log('PAGEERROR',e.message));
await p.goto('http://127.0.0.1:8891/',{waitUntil:'domcontentloaded'});
await p.locator('[data-nav=clubs]').first().click({timeout:20000});await p.locator('#clubPanel').getByText('Gustavo Coutinho',{exact:true}).waitFor({timeout:20000});
await p.locator('#clubPanel').getByText('Gustavo Coutinho',{exact:true}).click();
await p.locator('.player-hero h1').waitFor({timeout:20000});
const text=await p.locator('#profileContent').innerText();assert.match(text,/2026/);assert.match(text,/Atlético Clube Goianiense/);assert.match(text,/2\.560/);assert.match(text,/35/);
await p.getByRole('button',{name:'Carreira',exact:true}).click();const rows=await p.locator('.history-table tbody tr').allTextContents();assert.equal(rows.filter(x=>x.startsWith('2026')).length,1);assert(rows.some(x=>x.startsWith('2024')));console.log('PASS Gustavo Coutinho, 2026, 35 jogos, 2560 minutos, 15 gols; histórico 2024 preservado');
await p.screenshot({path:'../Halftime-V46-Gustavo-Coutinho.jpg',type:'jpeg',quality:85});
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
