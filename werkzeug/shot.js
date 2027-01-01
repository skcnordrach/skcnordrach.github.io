const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();fs.mkdirSync('/tmp/w/seite/bilder',{recursive:true});
const S=['index','aktuelles','spiele','mannschaften','training','kontakt','impressum','datenschutz'];
for(const [n,vp] of [['h',{width:390,height:844}],['p',{width:1440,height:900}]]){
 const c=await b.newContext({viewport:vp,deviceScaleFactor:1});const p=await c.newPage();
 const err=[];p.on('console',m=>{if(m.type()=='error')err.push(m.text())});p.on('pageerror',e=>err.push(String(e)));p.on('requestfailed',r=>err.push('FAIL '+r.url()));
 for(const s of S){await p.goto('http://localhost:8765/'+s+'.html');await p.waitForLoadState('networkidle');
  await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}window.scrollTo(0,0)});
  const o=await p.evaluate(()=>{const w=document.documentElement.clientWidth;const bad=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.right>w+1&&r.width>0&&!e.closest('.filter')}).slice(0,4).map(e=>e.tagName+'.'+e.className);return [document.documentElement.scrollWidth-w,bad,[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src)]});
  console.log(n,s,JSON.stringify(o),await p.evaluate(()=>document.body.scrollHeight));
  await p.screenshot({path:`/tmp/w/seite/bilder/${n}-${s}.jpg`,fullPage:true,quality:70});}
 console.log(n,'Fehler:',err);await c.close();}
await b.close()})();
