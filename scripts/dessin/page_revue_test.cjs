// Essaie la page de revue comme l'utilisateur : poser un point, écrire, dire « ça va », finir, revenir plus tard, sur ordinateur et au doigt ; chaque zoom doit tomber sur un nombre entier de pixels.
// node scripts/dessin/page_revue_test.cjs dossier → le compte rendu, et des captures revue-r1.png… dans le dossier temporaire
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),D=path.resolve(process.argv[2]||'.')+'/',S=require('os').tmpdir()+'/revue-';
const srv=http.createServer((q,r)=>{const f=D+(q.url==='/'?'index.html':q.url.slice(1).split('?')[0]);fs.existsSync(f)?r.end(fs.readFileSync(f)):(r.statusCode=404,r.end())}).listen(8123);
// une fausse base, comme celle de claude.ai : ce qui est écrit reste d'un chargement à l'autre
const base={};
(async()=>{const b=await chromium.launch();const err=[];
const page=async(vp,avec)=>{const c=await b.newContext({viewport:vp,hasTouch:vp.width<600}),p=await c.newPage();p.on('pageerror',e=>err.push(String(e)));p.on('console',m=>m.type()==='error'&&!/fonts|ERR_/.test(m.text())&&err.push(m.text()));
await p.route(/fonts\.g/,r=>r.abort());await c.exposeFunction('_set',(k,v)=>{base[k]=v});await c.exposeFunction('_get',()=>base);
if(avec)await p.addInitScript(()=>{window.claude={use:async()=>({doc:k=>({set:v=>window._set(k.split('/')[1],v)}),collection:()=>({get:async()=>{const o=await window._get();return{docs:Object.entries(o).map(([id,v])=>({id,exists:true,data:()=>v}))}}})})}});
await p.goto('http://localhost:8123/');await p.waitForTimeout(700);return p};
let p=await page({width:1280,height:800},true);await p.screenshot({path:S+'r1.png'});
await p.click('#img',{position:{x:300,y:200}});await p.keyboard.type('trop gris ici');await p.click('#z1');await p.waitForTimeout(200);await p.screenshot({path:S+'r2.png'});
await p.click('#apres');await p.waitForTimeout(300);await p.click('#oui');await p.waitForTimeout(300);console.log('après ça va :',await p.textContent('#titre'));
await p.click('nav button:first-child');await p.waitForTimeout(200);await p.fill('#libre','remarque puis ça va quand même');await p.click('#oui');await p.waitForTimeout(900);
await p.click('nav button:last-child');await p.fill('#tout','bon travail');await p.click('#fini');await p.waitForTimeout(900);await p.screenshot({path:S+'r3.png',fullPage:true});
console.log(await p.inputValue('#texte'));console.log('base',JSON.stringify(base));console.log('état :',await p.textContent('#etat'));
p=await page({width:1280,height:800},true);console.log('autre navigateur, reprend à :',await p.textContent('#titre'),'|',await p.textContent('#etat'));
p=await page({width:390,height:800},false);await p.screenshot({path:S+'r4.png',fullPage:true});console.log('téléphone, déborde :',await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),'|',await p.textContent('#etat'));
await p.tap('#img',{position:{x:200,y:90}});await p.waitForTimeout(200);console.log('points au doigt :',await p.locator('.pt').count());
for(const q of [1,1.25,1.5,2]){const c=await b.newContext({viewport:{width:1500,height:820},deviceScaleFactor:q}),p=await c.newPage();await p.route(/fonts\.g/,r=>r.abort());await p.goto('http://localhost:8123/');await p.waitForTimeout(500);const L=[];for(const n of [0,1,2]){await p.click('#z'+n);await p.waitForTimeout(80);L.push(await p.evaluate(()=>{const i=document.getElementById('img');return +(i.getBoundingClientRect().width/i.naturalWidth*devicePixelRatio).toFixed(3)+' '+i.style.imageRendering}))}console.log('écran x'+q,L.join(' | '));if(q===1.25){await p.click('#z1');await p.screenshot({path:S+'r5.png'})}}
console.log('erreurs',err);await b.close();srv.close()})();
