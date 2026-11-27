const fs=require('fs'),path=require('path'),http=require('http'),assert=require('assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_CORE_PATH||'playwright-core');
const root=path.resolve(__dirname,'..'),dist=path.join(root,'dist-v414');
const model=JSON.parse(fs.readFileSync(path.join(root,'DESIGN_ROUTE_MAP.json'))),content=JSON.parse(fs.readFileSync(path.join(root,'content.json')));
const mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.webp':'image/webp','.woff2':'font/woff2','.txt':'text/plain'};
const server=http.createServer((req,res)=>{let p=path.resolve(dist,'.'+new URL(req.url,'http://localhost').pathname);if(p!==dist&&!p.startsWith(dist+'/')){res.writeHead(403).end();return}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');if(!fs.existsSync(p)){res.writeHead(404).end();return}res.setHeader('Content-Type',mime[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res)});
const norm=s=>s.replace(/\s+/g,' ').trim();
(async()=>{
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const base=process.env.PREVIEW_BASE||'http://127.0.0.1:'+server.address().port,dir=path.join(root,'qa/v414/verified');
const b=await chromium.launch({executablePath:process.env.CHROMIUM_EXECUTABLE||undefined,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
fs.mkdirSync(dir,{recursive:true});
const viewports=[['wide',1800,1035],['desktop',1440,900],['laptop',1280,720],['medium',1024,768],['desktop-edge',901,900],['tablet-edge',900,900],['tablet',768,1024],['mobile',390,844],['small',320,740]];
const problems=[];
try{
const selected=model.entries.filter(e=>!process.env.QA_ROUTE||e.path===process.env.QA_ROUTE);assert.ok(selected.length,'Unknown QA_ROUTE');
const tasks=model.entries.flatMap((e,i)=>selected.includes(e)?viewports.map(([name,w,h])=>({e,i,name,w,h})):[]);
async function run(t){
 const {e,i,name,w,h}=t,c=content.entries[e.path],p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,reducedMotion:'reduce'});
 const errors=[];p.on('pageerror',x=>errors.push(x.message));p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
 try{
 const resp=await p.goto(base+e.path+'?yclid=qa-test&utm_source=yandex',{waitUntil:'load'});
 await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(x=>{x.loading='eager';return x.decode()}))});
 const v=await p.evaluate(()=>{
 const rect=x=>document.querySelector(x).getBoundingClientRect();
 const s=document.querySelector('.phone-copy strong'), art=document.querySelector('.hero-art,.hero-portrait');
 const rows=el=>[...el.querySelectorAll('dl.price-list>div')].map(x=>[x.querySelector('dt').innerText,x.querySelector('dd').innerText.replace(/ ₽$/,'')]);
 return {width:document.documentElement.scrollWidth,h1:document.querySelector('h1').innerText,h1Count:document.querySelectorAll('h1').length,offer:document.querySelector('.hero-offer').getAttribute('aria-label'),offerText:document.querySelector('.hero-offer').innerText,cta:rect('.hero .action').bottom,ctaText:document.querySelector('.hero .action').innerText,brandRight:rect('.brand').right,phoneLeft:rect('.phone-action').left,phoneRight:rect('.phone-action').right,phone:s.innerText,font:parseFloat(getComputedStyle(s).fontSize),phones:[...document.querySelectorAll('a[href^="tel:"]')].map(x=>x.getAttribute('href')),ids:[...document.querySelectorAll('[id]')].map(x=>x.id),doctors:[...document.querySelectorAll('.name')].map(x=>x.innerText),images:[...document.images].every(x=>x.naturalWidth>0),fonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family),noArch:[...document.querySelectorAll('.doctor-photo')].every(x=>getComputedStyle(x,':before').content==='none'),cost:document.querySelector('.cost').innerText,rows:rows(document.querySelector('.cost-data')).filter((_,i)=>i<document.querySelectorAll('.cost-data > dl.price-list > div').length),alternativeRows:document.querySelector('.cost-alternative')?rows(document.querySelector('.cost-alternative')):[],disclosure:document.querySelector('.price-transparency').innerText,topics:[...document.querySelectorAll('.cost [role=listitem]')].map(x=>x.innerText),materials:[...document.querySelectorAll('.material-option')].map(x=>[x.id,rows(x)]),faq:[...document.querySelectorAll('.answers details')].map(x=>[x.querySelector('summary').innerText,x.querySelector('p').textContent]),steps:[...document.querySelectorAll('.journey li')].map(x=>[x.querySelector('h3').innerText,x.querySelector('p').innerText]),related:document.querySelector('.bridge a:nth-child(2)').getAttribute('href'),allLinks:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')),disabled:[...document.querySelectorAll('#callback-form input,#callback-form button')].every(x=>x.disabled),robots:document.querySelector('meta[name="robots"]').content,artWidth:art.getBoundingClientRect().width,artHeight:art.getBoundingClientRect().height,sticky:!document.querySelector('.fixed-contacts').hidden}
 });
 assert.equal(resp.status(),200);assert.ok(v.width<=w,'overflow');assert.equal(norm(v.h1),e.hero.headline);assert.equal(v.h1Count,1);assert.equal(v.offer,e.hero.price);assert.equal(norm(v.offerText),norm(e.hero.price.replace(/ · /g,' ')));assert.ok(v.cta<=h,'CTA below fold '+v.cta);assert.ok(v.ctaText.startsWith(e.hero.cta));assert.ok(v.brandRight+4<=v.phoneLeft&&v.phoneRight<=w,'header overlap');assert.ok(v.font>=15);assert.equal(v.phone.replace(/\D/g,''),model.phoneCandidate.replace(/\D/g,''));assert.ok(v.phones.length>=3&&v.phones.every(x=>x==='tel:'+model.phoneCandidate));assert.ok(e.anchorIds.every(x=>v.ids.includes(x)));assert.equal(v.ids.length,new Set(v.ids).size);assert.ok(v.images&&v.fonts.includes('Onest')&&v.noArch&&v.disabled&&!v.sticky&&v.robots.includes('noindex'));assert.ok(v.related.includes('yclid=qa-test'));assert.ok(v.allLinks.every(x=>!x.startsWith('http')));assert.deepEqual(v.rows,c.prices);assert.deepEqual(v.alternativeRows,c.alternative?c.alternative.rowLabels.map(label=>[label,Object.fromEntries(content.entries[c.alternative.route].prices)[label]]):[]);assert.equal(norm(v.disclosure),norm(content.pricingDisclosure.title+' '+content.pricingDisclosure.text));assert.deepEqual(v.topics,c.priceTopics||[]);assert.deepEqual(v.faq,c.faq);assert.deepEqual(v.steps,c.steps);
 for(const k of c.doctors){const d=content.doctors[k],unit=d.experienceYears===21?'год':'лет';assert.ok(v.doctors.some(x=>x.includes(d.name)&&norm(x).includes(d.experienceYears+' '+unit+' опыта')),'doctor missing '+k)}
 for(const clause of c.note.split('. '))assert.ok(norm(v.cost).includes(clause.replace(/\.$/,'')),'price note missing '+clause);
 if(e.family==='prost')assert.deepEqual(v.materials,Object.entries(content.materials).map(([k,x])=>[k,x.rows]));
 if(c.theme==='consult'){assert.ok(v.offer==='Консультация — бесплатно'&&v.cost.includes('бесплатно')&&!v.cost.includes('3 500')&&!v.cost.includes('Первичный приём'));}if(c.theme==='all'){assert.deepEqual(v.rows,[['Композитный протез на титановой балке','180 000'],['Металлокерамическая конструкция','220 000'],['Циркониевая конструкция','299 000']]);assert.equal(v.offer,'Хирургический этап All-on-4 — 220 000 ₽');assert.ok(!v.cost.includes('408 000')&&!v.cost.includes('Уточняется')&&v.cost.includes('оплачивается отдельно')&&v.cost.includes('одинаковы для All-on-4 и All-on-6'));}if(e.priceDisclosure)assert.ok(norm(v.cost).includes(e.priceDisclosure.text),'course price missing');
 if(c.theme==='consult'){
  const artFacts=await p.evaluate(async()=>{const bg=getComputedStyle(document.querySelector('.consult-atmosphere')).backgroundImage;const u=bg.match(/url\(["']?(.*?)["']?\)/)?.[1];const im=new Image();im.src=u;await im.decode();const method=document.querySelector('.consult-clinic img');const a=document.querySelector('.hero-portrait .portrait').getBoundingClientRect(),n=document.querySelector('.hero-portrait .name').getBoundingClientRect();return {bg:u,backgroundWidth:im.naturalWidth,methodSrc:method.getAttribute('src'),methodWidth:method.naturalWidth,nonOverlap:a.right<=n.left+1||a.bottom<=n.top+1};});
  assert.ok(artFacts.bg.endsWith('/assets/consult-architecture-v43.webp')&&artFacts.backgroundWidth===1536);assert.equal(artFacts.methodSrc,'/assets/consult-restoration-v43.webp');assert.equal(artFacts.methodWidth,1536);assert.ok(artFacts.nonOverlap,'physician identification overlaps portrait');assert.equal(await p.locator('#doctor-kocharov.hero-portrait .portrait').count(),1);
  const geometry=await p.evaluate(()=>{const r=s=>document.querySelector(s).getBoundingClientRect();return {cover:r('.cover').bottom,hero:r('.hero').bottom,bridge:r('.bridge').bottom,bridgeTop:r('.bridge').top,bridgeCenter:(r('.bridge').top+r('.bridge').bottom)/2,cta:r('.hero .action').bottom,name:Math.max(...[...document.querySelector('.hero-portrait .name').children].map(el=>el.getBoundingClientRect().bottom)),method:r('.consult-story').top,header:r('.mast').bottom,title:r('h1').top,mask:getComputedStyle(document.querySelector('.consult-clinic img')).maskImage};});
  assert.ok(Math.abs(geometry.method-geometry.hero)<=1,'scene gap '+JSON.stringify(geometry));assert.ok(Math.abs(geometry.bridgeCenter-geometry.hero)<=8,'bridge not centered '+JSON.stringify(geometry));assert.ok(geometry.cta<geometry.bridgeTop&&geometry.name<=geometry.bridgeTop+1,'bridge obscures content '+JSON.stringify(geometry));assert.ok(geometry.mask!=='none','missing image fade');if(w>=901)assert.ok(geometry.title-geometry.header<=20,'excess top gap');
  if(process.env.QA_CAPTURE!=='0'&&['wide','desktop','mobile'].includes(name)){await p.locator('.cover').screenshot({path:path.join(dir,'consult-'+name+'-cover.png')});await p.locator('.consult-story').screenshot({path:path.join(dir,'consult-'+name+'-method.png')});await p.evaluate(()=>scrollTo(0,0));}
 }
 const joint=await p.evaluate(()=>{const r=s=>document.querySelector(s).getBoundingClientRect();const hero=r('.hero'),nav=r('.bridge'),next=r('.care-sequence');return {delta:(nav.top+nav.bottom)/2-hero.bottom,scene:next.top-hero.bottom,cta:r('.hero .action').bottom,navTop:nav.top,mask:getComputedStyle(document.querySelector('.hero-art,.consult-atmosphere')).maskImage}});
 assert.ok(Math.abs(joint.delta)<=8&&Math.abs(joint.scene)<=1&&joint.cta<joint.navTop&&joint.mask!=='none','scene transition '+JSON.stringify(joint));
 if(process.env.QA_CAPTURE!=='0'&&['desktop','mobile'].includes(name)){await p.evaluate(()=>scrollTo(0,Math.max(0,document.querySelector('.bridge').getBoundingClientRect().top+scrollY-200)));await p.screenshot({path:path.join(dir,i+'-'+name+'-transition.png')});await p.evaluate(()=>scrollTo(0,0));}
 if(c.theme!=='consult'){
 const scene=await p.evaluate(()=>{const q=document.querySelector('.team-portraits')||document.querySelector('.story');const el=innerWidth<=700&&q.classList.contains('story')?q.querySelector('.doctor-photo'):q;const pseudo=innerWidth<=700&&q.classList.contains('story')?':after':':before';return {bg:getComputedStyle(el,pseudo).backgroundImage,content:getComputedStyle(el,pseudo).content,portraits:[...q.querySelectorAll('.portrait')].map(x=>x.naturalWidth)}});
 assert.ok(scene.bg.includes('consult-architecture-v43.webp')&&scene.content!=='none'&&scene.portraits.every(x=>x>0),'missing physician scene '+JSON.stringify(scene));
 if(process.env.QA_CAPTURE!=='0'&&['desktop','mobile'].includes(name)){await p.locator('.story,.team').first().screenshot({path:path.join(dir,i+'-'+name+'-doctor.png')});await p.evaluate(()=>scrollTo(0,0));}
 }
 const clean=await p.evaluate(()=>{
 const gallery=document.querySelector('.clinic-gallery'),imgs=[...gallery.querySelectorAll('img')],rects=imgs.map(x=>x.getBoundingClientRect()),text=document.body.innerText;
 return {count:imgs.length,dimensions:rects.map(r=>[r.x,r.y,r.width,r.height]),equal:Math.abs(rects[0].width-rects[1].width)<1&&Math.abs(rects[0].height-rects[1].height)<1&&Math.abs(rects[0].top-rects[1].top)<1,alt:imgs.every(x=>x.alt.includes('Орбитальной, 15')),captionCount:document.querySelectorAll('figcaption:not(.name),.gallery-caption,.scene-credit,.preview-label,.preview-state').length,technical:/Иллюстративное изображение|иллюстративный фон|На фотографиях —|Предпросмотр|Lilith|Начните со встречи с врачом/.test(text),warning:document.querySelector('.warning').innerText,form:document.querySelector('.form-note').innerText,locations:[...document.querySelectorAll('.addresses h3')].map(x=>x.innerText),hours:[...document.querySelectorAll('.addresses p')].map(x=>x.innerText)};
 });
 assert.ok(clean.count===2&&clean.equal&&clean.alt,'clinic gallery '+JSON.stringify(clean));assert.equal(clean.captionCount,0);assert.equal(clean.technical,false);assert.equal(clean.warning,'Имеются противопоказания. Необходима консультация специалиста.');assert.equal(clean.form,'Онлайн-запись пока недоступна. Позвоните в клинику.');assert.deepEqual(clean.locations,['ул. Орбитальная, 15','ул. Кулагина, 21']);assert.deepEqual(clean.hours,['Пн–Сб 09:00–20:00','Пн–Сб 09:00–20:00']);
 if(process.env.QA_CAPTURE!=='0'&&i===0&&['desktop','mobile'].includes(name))await p.locator('.clinics').screenshot({path:path.join(dir,'clinic-'+name+'.png')});
 if(process.env.QA_CAPTURE!=='0'&&i===0&&['desktop','mobile'].includes(name))await p.evaluate(()=>scrollTo(0,0));
 assert.equal(errors.length,0,errors.join(' '));
 if(process.env.QA_CAPTURE!=='0'&&['desktop','mobile'].includes(name)){await p.locator('.cost').screenshot({path:path.join(dir,i+'-'+name+'-cost.png')});await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:path.join(dir,i+'-'+name+'.png')});await p.screenshot({path:path.join(dir,i+'-'+name+'-full.png'),fullPage:true})}
 await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(50);
 assert.equal(await p.locator('.mast-contacts .quick-book').isVisible(),true);
 assert.equal(await p.locator('.fixed-contacts').isVisible(),false);
 for(const y of [150,1300,100000]){
  await p.evaluate(y=>scrollTo(0,y),y);await p.waitForTimeout(70);
  const dock=await p.evaluate(()=>{
   const d=document.querySelector('.fixed-contacts'),r=d.getBoundingClientRect();
   const hit=[...d.querySelectorAll('a')].every(a=>{const q=a.getBoundingClientRect();return a.contains(document.elementFromPoint(q.x+q.width/2,q.y+q.height/2))});
   return {visible:!d.hidden,position:getComputedStyle(d).position,top:r.top,right:r.right,left:r.left,bottom:r.bottom,hit,mast:getComputedStyle(document.querySelector('.mast-contacts')).visibility,width:document.documentElement.scrollWidth};
  });
  assert.ok(dock.visible&&dock.position==='fixed'&&dock.top>=0&&dock.top<=20&&dock.left>=0&&dock.right<=w&&dock.bottom<=88&&dock.hit&&dock.mast==='hidden'&&dock.width<=w,JSON.stringify(dock));
 }
 await p.locator('.fixed-contacts .quick-book').click();assert.ok(p.url().endsWith('#callback'));
 await p.waitForTimeout(80);assert.equal(await p.locator('.fixed-contacts').isVisible(),true);
 const destination=await p.locator('#callback').boundingBox();assert.ok(destination.y>=0&&destination.y<h,'callback not in view');
 await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(80);assert.equal(await p.locator('.fixed-contacts').isVisible(),false);
 if(name==='mobile'){await p.locator('.answers summary').first().click();assert.notEqual(await p.locator('.answers details').first().getAttribute('open'),null)}

 console.log(JSON.stringify({route:e.path,name,w,cta:Math.round(v.cta),ok:true}));
 }catch(err){problems.push({route:e.path,name,error:err.message});console.error(JSON.stringify(problems.at(-1)));}finally{await p.close()}
}
for(let i=0;i<tasks.length;i+=3)await Promise.all(tasks.slice(i,i+3).map(run));
const p=await b.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
for(const e of selected){for(const link of e.sitelinks){const url=new URL(base+link.target);const fragment=url.hash.slice(1);url.hash='';const r=await p.goto(url.href+'?qa=sitelink',{waitUntil:'domcontentloaded'});if(r)assert.equal(r.status(),200);else assert.equal((await p.request.get(url.href)).status(),200);if(fragment)assert.ok(await p.locator('[id="'+fragment+'"]').count()===1,link.target)}}
for(const u of ['/','/privacy/','/requisites/','/review-v3/','/robots.txt'])assert.equal((await p.goto(base+u)).status(),200);
await p.close();
if(!process.env.QA_ROUTE||process.env.QA_ROUTE==='/implantation/')for(const mode of ['no-preference','reduce']){
 const p=await b.newPage({viewport:{width:1440,height:900},reducedMotion:mode});await p.goto(base+'/implantation/',{waitUntil:'load'});
 const start=await p.evaluate(()=>getComputedStyle(document.querySelector('.hero-image')).transform);
 await p.evaluate(()=>scrollTo({top:420,behavior:'instant'}));await p.waitForTimeout(200);
 const end=await p.evaluate(()=>getComputedStyle(document.querySelector('.hero-image')).transform);
 if(mode==='no-preference')assert.notEqual(start,end);else assert.equal(end,'none');
 await p.evaluate(()=>document.querySelector('.cost').scrollIntoView({behavior:'instant',block:'center'}));await p.waitForTimeout(100);
 const anim=await p.evaluate(()=>document.querySelector('.cost-data').getAnimations().some(a=>a.playState==='running'));assert.equal(anim,mode==='no-preference');await p.close();
}
if(problems.length)throw Error(JSON.stringify(problems));
console.log('PASS: '+tasks.length+' viewport/route combinations, '+selected.reduce((n,e)=>n+e.sitelinks.length,0)+' ad sitelinks, supporting pages, interactions'+(!process.env.QA_ROUTE?', motion':''));
}finally{await b.close();server.close()}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});
