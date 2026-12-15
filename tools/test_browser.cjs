// SPDX-License-Identifier: GPL-3.0-or-later
// Optional developer check. Install Playwright separately. Set BROWSER_EXE
// for a local Chromium browser and QA_SHOTS for an external output folder.
// Offline, local-only acceptance tests. No requests leave the browser context.
const {chromium}=require('playwright');
const path=require('node:path'),fs=require('node:fs');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..');
const action=process.argv[2]||'atlas';
if(!['atlas','tour','layout','complete'].includes(action))throw Error('Expected atlas, tour, layout or complete');
const out=process.env.QA_SHOTS;
if(out)fs.mkdirSync(out,{recursive:true});
const pageURL=f=>pathToFileURL(path.join(root,f)).href;
const shots=filename=>path.join(out,filename+'.jpg');
const modes=['Oxford-Rain-32fps','Through-the-Gates','After-Rain','School-to-Market','Stone-Carving'];
const lengths=[4254,896,1536,1536,1024];
async function visit(){
 const browser=await chromium.launch({executablePath:process.env.BROWSER_EXE,headless:true,
 args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions','--disable-component-update']});
 try{
  console.log('Browser',browser.version(),'mode',action);
  const errors=[],remote=[];
  const ctx=await browser.newContext({viewport:{width:1440,height:990},offline:true,acceptDownloads:false});
  await ctx.route(/^https?:/i,async route=>{remote.push(route.request().url());await route.abort()});
  const page=await ctx.newPage();
  page.setDefaultTimeout(30000);
  page.on('pageerror',err=>errors.push(err.message));
  page.on('request',req=>{if(/^https?:/i.test(req.url()))remote.push(req.url())});
  page.on('console',msg=>{if(msg.type()==='error'&&action!=='layout')console.log('console',msg.text().slice(0,120))});
  const capture=async name=>out&&page.screenshot({path:shots(name),type:'jpeg',quality:94,animations:'disabled'});
  const size=async(width,height)=>{
    await page.setViewportSize({width,height});
    const sw=await page.evaluate(()=>document.documentElement.scrollWidth);
    console.log('Viewport',width,height,'content',sw);
    assert(sw<=width+1,sw);
  };
  if(action==='atlas'||action==='complete'){
   await page.goto(pageURL('Oxford-Atlas.html'));
   await page.evaluate(()=>document.fonts.ready);
   assert.equal(await page.locator('#sections button').count(),12);
   assert.equal(await page.locator('#part option').count(),12);
   const images=new Set();
   const rows=JSON.parse(fs.readFileSync(path.join(root,'data/plates.json'),'utf8'));
   for(let i=0;i<40;i++){
    const img=page.locator('#hero');
    await img.evaluate(el=>el.decode());
    const rel=await img.getAttribute('src');
    images.add(rel);
    const view=rows[rel.slice(5,-4)];
    assert(view,rel);
    assert.equal(await page.locator('#serial').textContent(),String(i+1).padStart(2,'0')+' / 40');
    assert.equal(await page.locator('#heading').textContent(),view.heading.toFixed(1)+'°');
    assert.equal(await page.locator('#pose').textContent(),view.source);
    const active=page.locator('#thumbs button[aria-pressed=true] img');
    assert.equal(await active.getAttribute('src'),rel);
    await page.click('#next');
   }
   assert.equal(images.size,40);
   await page.click('#enlarge');await page.keyboard.press('ArrowLeft');
   assert.equal(await page.locator('#large').getAttribute('src'),'docs/images/carfax.jpg');
   await page.keyboard.press('Escape');
   await page.locator('#plan').click({position:{x:24,y:84}});
   await page.selectOption('#part',{index:1});
   await page.locator('#thumbs button').nth(1).click();
   assert.equal(await page.locator('#hero').getAttribute('src'),'docs/carvings/dial.jpg');
   await page.evaluate(()=>scrollTo(0,0));
   await capture('atlas-dial');
   await page.locator('#sections button').nth(0).click();
   await page.evaluate(()=>scrollTo(0,0));
   for(const [w,h] of [[1440,1000],[1080,800],[768,920],[390,930],[320,900]]){
    await size(w,h);
    if([1440,390].includes(w))await capture('atlas-'+w);
   }
   console.log('40 plates at 12 sites');
   await page.setViewportSize({width:1440,height:990});
  }
  if(action==='layout'||action==='complete'){
   await page.goto(pageURL('index.html'));
   await page.evaluate(()=>document.fonts.ready);
   assert.equal(await page.locator('nav button').count(),5);
   const offlineFiles=await page.evaluate(()=>[...document.querySelectorAll('a[href],img[src]')].map(a=>a.getAttribute('href')||a.getAttribute('src')).filter(x=>x&&!/^(https?:|#|data:)/.test(x)));
   for(const name of offlineFiles)if(!fs.existsSync(path.join(root,name))&&action!=='layout')throw Error('missing dependency '+name);
   if(action!=='layout'){
    for(let i=0;i<modes.length;i++){
     await page.locator('nav button').nth(i).click();
     await page.waitForFunction(()=>document.querySelector('video').readyState>=1);
     const params=await page.locator('#film').evaluate(v=>[v.currentSrc,v.duration,v.videoWidth,v.videoHeight,v.error?.message]);
     console.log(modes[i],params.slice(1));
     assert.equal(params[0],pageURL(modes[i]+'.mp4'));assert(Math.abs(params[1]-lengths[i]/32)<.02);
     assert.equal(params[2],1920);assert.equal(params[3],1080);assert(!params[4]);
     assert.equal(await page.locator('#stops button').count(),[12,2,6,12,8][i]);
     await page.selectOption('#rate','0.5');
     for(let j=0;j<await page.locator('#stops button').count();j++){
      await page.locator('#stops button').nth(j).click();
      await page.waitForFunction(()=>{let v=document.querySelector('video');return !v.paused&&!v.seeking&&v.readyState>=2&&!v.error});
      await page.locator('#film').evaluate(v=>v.pause());
      assert.equal(await page.locator('#stops button').nth(j).getAttribute('aria-current'),'true');
      assert.equal(await page.locator('#film').evaluate(v=>v.playbackRate),.5);
      assert(!/NaN|undefined/.test(await page.locator('#pointer').getAttribute('transform')));
     }
     await page.click('#plus');
     await page.waitForFunction(()=>!document.querySelector('video').seeking);
     const t=await page.locator('#film').evaluate(v=>v.currentTime);
     await page.click('#minus');
     await page.waitForFunction(()=>!document.querySelector('video').seeking);
     const t2=await page.locator('#film').evaluate(v=>v.currentTime);
     assert(Math.abs(t-t2-1/32)<.002,[t,t2]);
     await page.selectOption('#rate','1');
    }
    await page.locator('nav button').nth(0).click();
    await page.waitForFunction(()=>document.querySelector('video').readyState>=1);
    await page.selectOption('#state','clearing');
    await page.locator('#position').evaluate(el=>{el.value=63;el.dispatchEvent(new Event('input'))});
    assert.equal(await page.locator('#edge').evaluate(el=>el.style.left),'63%');
    for(const n of [0,1,15,16,22,39]){
     await page.locator('.images button').nth(n).click();
     await page.locator('#full').evaluate(el=>el.decode());
     assert(await page.locator('#full').evaluate(el=>el.naturalWidth>=1920));
     const old=await page.locator('#full').getAttribute('src');
     await page.keyboard.press('ArrowRight');
     assert.notEqual(await page.locator('#full').getAttribute('src'),old);
     await page.keyboard.press('ArrowLeft');
     assert.equal(await page.locator('#full').getAttribute('src'),old);
     await page.keyboard.press('Escape');
    }
    await page.evaluate(()=>scrollTo(0,0));
    const decoded=await page.evaluate(async()=>{let n=0;for(let el of document.querySelectorAll('img')){el.loading='eager';if(el.src){await el.decode();if(el.naturalWidth>0)n++}}return n});
    console.log('Decoded in gallery and comparator',decoded);
    assert(decoded>=42);
   }
   for(const [w,h] of [[1440,990],[1024,800],[720,900],[390,844],[320,810]]){
    await size(w,h);
    if([1440,390].includes(w))await capture('guide-'+action+'-'+w);
   }
  }
  if(action==='tour'||action==='complete'){
   await page.setViewportSize({width:1440,height:944});
   await page.goto(pageURL('Oxford-360.html'),{timeout:90000});
   await page.waitForFunction(()=>document.querySelector('#nav').children.length===12);
   await page.waitForFunction(()=>typeof spot!=='undefined'&&spot===0);
   console.log('Panorama WebGL',await page.evaluate(()=>!document.querySelector('#view').hidden));
   await page.waitForTimeout(700);
   await capture('tour-'+action);
   for(const [i,key] of [...'123456789abc'].entries()){
    await page.keyboard.press(key);
    await page.waitForFunction(idx=>document.querySelector('#nav').children[idx].getAttribute('aria-pressed')==='true',i);
    await page.waitForTimeout(100);
   }
   await page.keyboard.press(']');
   await page.waitForFunction(()=>document.querySelector('#nav').children[0].getAttribute('aria-pressed')==='true');
   await page.click('#audio');
   await page.waitForFunction(()=>document.querySelector('#audio').getAttribute('aria-pressed')==='true');
   await page.click('#audio');
   await page.waitForFunction(()=>document.querySelector('#audio').getAttribute('aria-pressed')==='false');
   await page.click('#more');
   assert(await page.locator('#info').isVisible());await page.keyboard.press('Escape');
   await size(390,844);await capture('tour-'+action+'-390');
  }
  assert.deepEqual(errors,[]);assert.deepEqual(remote,[]);
  console.log('No external requests or script errors');
 }finally{await browser.close()}
}
visit().catch(e=>{console.error(e);process.exitCode=1});
