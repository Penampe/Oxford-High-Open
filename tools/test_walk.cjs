// SPDX-License-Identifier: GPL-3.0-or-later
// Run from the complete edition root. --preview skips media presence checks.
// This exercises DOM events with stubs, not WebGL or H.264 decoding.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const preview=process.argv.includes('--preview');
const media=file=>assert(preview||fs.existsSync(file),'Missing '+file);
const read=f=>fs.readFileSync(f,'utf8').split('<script>')[1].split('</script>')[0];
const events={};
let calls=0;
const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getParameter:()=>4096,drawArrays:()=>calls++},{get:(t,k)=>t[k]||(()=>{})})
class Element{
 constructor(){this.children=[];this.attrs={};this.style={};this.clientWidth=1430;this.clientHeight=868;this.currentTime=0}
 getContext(){return gl}
 replaceChildren(){this.children=[]}
 append(x){this.children.push(x)}
 play(){this.paused=false;return Promise.resolve()}
 pause(){this.paused=true}
 setAttribute(a,b){this.attrs[a]=b}
 setPointerCapture(){}
 showModal(){this.open=true}
 close(){this.open=false}
}
class Image{
 set src(v){this.uri=v;assert(v.startsWith('data:image/jpeg;base64,/9j'));this.onload()}
 get src(){return this.uri}
}
class Audio extends Element{
 constructor(v){super();assert(v.startsWith('data:audio/wav;base64,UklG'));this.paused=true}
}
const markup=fs.readFileSync('index.html','utf8');
const dom={},nav=Array.from(markup.split('<nav ')[1].split('</nav>')[0].matchAll(/<button>(.*?)<span>/g),m=>Object.assign(new Element(),{textContent:m[1]}));
assert.equal(nav.length,5);
assert(markup.includes('href="Oxford-360.html"'));
const document={getElementById:id=>dom[id]??=new Element(),createElement:()=>new Element(),querySelectorAll:()=>nav};
const ctx=vm.createContext({document,Audio,Image,devicePixelRatio:1,innerWidth:1430,innerHeight:868,addEventListener:(k,f)=>events[k]=f});
vm.runInContext(read('index.html'),ctx);
assert.equal(dom.stops.children.length,12);
assert.equal(dom.carvings.children.length,17);
assert.equal(dom.studies.children.length,12);
assert.equal(dom.images.children.length,11);
const films=['Oxford-Rain-32fps.mp4','Through-the-Gates.mp4','After-Rain.mp4','School-to-Market.mp4','Stone-Carving.mp4'];
assert.deepEqual([...markup.matchAll(/'([\w-]+\.mp4)'/g)].map(m=>m[1]),films);
assert.equal(dom.film.src,films[0]);
assert.equal(dom.film.poster,'docs/images/bridge.jpg');
const poseTable=f=>fs.readFileSync('data/'+f+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split(',').map(Number));
const pace=poseTable('pace');
const starts=[-83,-22,86,161,237,308,382,505,576,648,722,790].map(s=>{
 const target=337+(s+83)*14400/923;
 return pace.reduce((best,row)=>Math.abs(row[2]-target)<Math.abs(best[2]-target)?row:best)[1];
});
const tracks=[null,poseTable('gates'),poseTable('short'),poseTable('west'),poseTable('carving')];
const lengths=[132.9375,28,48,48,32],intervals=[0,14,8,4,4];
for(let i of [1,2,3,4,0]){
 nav[i].onclick();media(dom.film.src);media(dom.film.poster);
 assert.equal(dom.film.src,films[i]);assert.equal(dom.film.currentTime,0);
 assert.equal(dom.save.href,films[i]);
 assert.equal(nav[i].attrs['aria-pressed'],'true');
 assert.equal(dom.film.attrs['aria-label'],nav[i].textContent);
 assert.equal(dom.stops.children.length,[12,2,6,12,8][i]);
 for(let [j,b] of dom.stops.children.entries()){
   b.onclick();
   if(i!==0)assert.equal(dom.film.currentTime,j*intervals[i]);
   if(i===0)assert.equal(dom.film.currentTime,starts[j]);
   assert.equal(b.attrs['aria-current'],'true');
   assert.equal(dom.stops.children.filter(e=>e.attrs['aria-current']==='true').length,1);
   assert(!/NaN|undefined/.test(dom.pointer.attrs.transform));
 }
 for(let t=0;t<=lengths[i];t+=.03125){
   dom.film.currentTime=t;dom.film.ontimeupdate();
   assert(!/NaN|undefined|Infinity/.test(dom.pointer.attrs.transform));
   if(tracks[i]){
     const track=tracks[i],row=Math.min(Math.floor(t*8),lengths[i]*8-1);
     const stride=track.length===lengths[i]*32?4:1;
     const left=track[row*stride],right=track[Math.min(row+1,lengths[i]*8-1)*stride];
     const ratio=(Math.floor((left[0]-1)/(32*intervals[i]))===Math.floor((right[0]-1)/(32*intervals[i])))?8*t-row:0;
     const expected=left.map((v,k)=>v+ratio*(k===3?((right[k]-v+540)%360-180):right[k]-v));
     assert.equal(left[0],4*row+1);
     const values=dom.pointer.attrs.transform.match(/[-\d.]+/g).map(Number);
     assert.equal(values.length,3);
     values.forEach((v,j)=>assert(Math.abs(v-expected[j+1])<.000501,'Position outside camera rounding tolerance'));
   }
 }
 assert.equal(dom.frame.textContent.split(' / ')[0],String(lengths[i]*32).padStart(4,'0'));
 dom.plus.onclick();assert.equal(dom.film.currentTime,lengths[i]-1/32);assert(dom.film.paused);
 dom.minus.onclick();assert.equal(dom.film.currentTime,lengths[i]-2/32);
 dom.film.currentTime=0;dom.minus.onclick();assert.equal(dom.film.currentTime,0);
 dom.plus.onclick();assert.equal(dom.film.currentTime,1/32);
 dom.rate.value='0.5';dom.rate.onchange();assert.equal(dom.film.playbackRate,.5);
 dom.rate.value='1';dom.rate.onchange();assert.equal(dom.film.playbackRate,1);
 console.log(dom.film.src,dom.place.textContent,dom.measure.textContent,dom.pointer.attrs.transform);
 assert(!dom.pointer.attrs.transform.includes('NaN'));
}
media('Surfaces/fresh.jpg');
for(const p of [0,24,50,97,100]){
 dom.position.value=String(p);dom.position.oninput();assert.equal(dom.edge.style.left,p+'%');
 assert.equal(dom.under.style.clipPath,'inset(0 '+(100-p)+'% 0 0)');
}
for(const state of ['clearing','dry']){
 dom.state.value=state;dom.state.onchange();assert.equal(dom.under.src,'Surfaces/'+state+'.jpg');
 media(dom.under.src);
}
const plates='danby magdalen schools viva caroline crown mary anne james porch madonna oriel kings allegory founder dial oxlip'.split(' ');
const gallery=new Set();
for(let [i,b] of [...dom.carvings.children,...dom.studies.children,...dom.images.children].entries()){
 b.onclick();assert(dom.plate.open);media(dom.full.src);gallery.add(dom.full.src);
 assert.equal(dom.original.href,dom.full.src);
 assert.equal(dom.atlas.href,'Oxford-Atlas.html#'+dom.full.src.slice(5,-4));
 assert(b.innerHTML.includes('src="'+dom.full.src+'"'));
 if(i<17)assert.equal(dom.full.src,'docs/carvings/'+plates[i]+'.jpg');
 else assert(dom.full.src.startsWith('docs/images/'));
 const src=dom.full.src;dom.next.onclick();assert.notEqual(dom.full.src,src);
 dom.prev.onclick();assert.equal(dom.full.src,src);
 dom.plate.onkeydown({key:'ArrowLeft',preventDefault(){}});
 if(i===0)assert.equal(dom.full.src,'docs/images/carfax.jpg');
 dom.plate.onkeydown({key:'ArrowRight',preventDefault(){}});
 assert.equal(dom.full.src,src);dom.close.onclick();assert(!dom.plate.open);
}
assert.equal(gallery.size,40);
if(process.argv.includes('--walk-only')){console.log('walk controls OK');process.exit(0)}
const vr=vm.createContext({document,Audio,Image,devicePixelRatio:1,innerWidth:1430,innerHeight:868,addEventListener:(k,f)=>events[k]=f});
vm.runInContext(read('Oxford-360.html'),vr);
assert.equal(dom.nav.children.length,12);
for(let [i,key] of [...'123456789abc'].entries()){
 events.keydown({key});console.log(dom.title.textContent);
 assert.equal(dom.nav.children[i].attrs['aria-pressed'],'true');
 dom.view.onpointerdown({clientX:122,clientY:250});
 dom.view.onpointermove({clientX:935,clientY:390});
 dom.view.onwheel({preventDefault(){},deltaY:-100});dom.view.onlostpointercapture();
}
assert.equal(calls,37);
events.keydown({key:']'});assert.equal(dom.nav.children[0].attrs['aria-pressed'],'true');
events.keydown({key:'['});assert.equal(dom.nav.children[11].attrs['aria-pressed'],'true');
(async()=>{await dom.audio.onclick();assert.equal(dom.audio.attrs['aria-pressed'],'true');await dom.audio.onclick();assert.equal(dom.audio.attrs['aria-pressed'],'false');console.log('controls OK')})()
