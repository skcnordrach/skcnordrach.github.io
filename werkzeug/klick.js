const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const ok=(n,v)=>console.log(v?'ok  ':'FEHL',n);
const c=await b.newContext({viewport:{width:390,height:844}});const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(String(e)));
await p.goto('http://localhost:8765/index.html');
await p.click('.menue');ok('Menü offen',await p.isVisible('#klapp'));
await p.screenshot({path:'bilder/menue.jpg',quality:70});
await p.click('#klapp a[href="spiele.html"]');await p.waitForSelector('.filter');
ok('Spiele geladen, Hash',(await p.title()).startsWith('Spiele')&&(await p.evaluate(()=>location.hash))==='#spiele');
ok('Menü zu',!(await p.isVisible('#klapp')));
ok('Menüpunkt aktiv',await p.evaluate(()=>document.querySelector('#klapp a.aktiv').textContent)==='Spiele');
const alle=await p.locator('#naechste .zeile:visible').count();
await p.click('.filter button[data-f="3"]');
const m3=await p.locator('#naechste .zeile:visible').count();
ok(`Filter M3: ${m3} von ${alle}`,m3===9&&alle===27);
ok('Nur eine Tabelle',await p.locator('.tabellen article:visible').count()===1);
ok('Ergebnisse M3',await p.locator('#ergebnisse .zeile:visible').count()===8);
await p.screenshot({path:'bilder/filter.jpg',quality:70});
await p.click('.filter button[data-f="0"]');ok('Alle wieder',await p.locator('#naechste .zeile:visible').count()===27);
await p.click('.marke');await p.waitForSelector('.held');ok('Zur Startseite',await p.evaluate(()=>location.hash)==='#index');
await p.click('.wir li:nth-child(2) a');await p.waitForSelector('.teams');ok('Mannschaft 2 angesprungen',await p.evaluate(()=>{const r=document.getElementById('m2').getBoundingClientRect();return r.top>=-2&&r.top<200}));
await p.click('#m2 .mehr');await p.waitForSelector('.filter');ok('Filter aus Link M2',await p.getAttribute('.filter button[data-f="2"]','aria-pressed')==='true');
await p.goto('http://localhost:8765/index.html#training');await p.waitForSelector('.gross-zeit');ok('Direktlink #training',true);
await p.goto('http://localhost:8765/aktuelles.html#n2');ok('Anker n2',await p.evaluate(()=>document.getElementById('n2').getBoundingClientRect().top<300));
// Ohne Nachladen: normale Links
await p.route('**/*.html',r=>r.request().resourceType()==='fetch'?r.abort():r.continue());
await p.goto('http://localhost:8765/index.html');await p.click('.held .kn');await p.waitForURL('**/training.html');ok('Ersatzweg ohne Nachladen',true);
// alle internen Links und Dateien
const fs=require('fs');let fehl=[];
for(const f of fs.readdirSync('aus').filter(x=>x.endsWith('.html'))){const t=fs.readFileSync('aus/'+f,'utf8');
 for(const m of t.matchAll(/(?:href|src)="([^"#:]+)(#[^"]*)?"/g)){if(!fs.existsSync('aus/'+m[1]))fehl.push(f+': '+m[1]);
  else if(m[2]&&m[1].endsWith('.html')&&!/^#m[123]$/.test(m[2])&&!fs.readFileSync('aus/'+m[1],'utf8').includes('id="'+m[2].slice(1)+'"'))fehl.push(f+': Anker '+m[0]);}}
ok('Interne Links und Dateien '+JSON.stringify(fehl),!fehl.length);
console.log('Fehler:',err);await b.close()})();
