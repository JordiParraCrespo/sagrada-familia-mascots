// what a visitor sees on a slow connection: opens the plaza, then clicks Mason while its photographs are still on their way
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');const root=path.join(__dirname,'out'),ty={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png'};
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url==='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}const go=()=>{r.writeHead(200,{'content-type':ty[path.extname(f)]});r.end(fs.readFileSync(f))};/[pu]-mas|[pu]-raft|[pu]-fac|[pu]-beam|[pu]-crown/.test(f)?setTimeout(go,1800):go()}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const calm of['no-preference','reduce']){
 const x=await b.newContext({viewport:{width:900,height:560},reducedMotion:calm}),p=await x.newPage(),t=Date.now(),T=()=>((Date.now()-t)/1000).toFixed(1);p.on('pageerror',e=>console.log('PE',e.stack.slice(0,400)));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**',r=>r.fulfill({contentType:'text/javascript',body:fs.readFileSync(path.join(__dirname,'../../w/node_modules/three',r.request().url().split('three@0.170.0/')[1]))}));await p.route('https://fonts.*/**',r=>r.abort());
 await p.goto('http://localhost:'+srv.address().port+'/');await p.waitForFunction('self.ready',null,{timeout:170000});await p.evaluate('dbg.set(.25)');console.log(calm,T(),'ready');await p.click('#v-mason');let last='',t1=Date.now();
 while(Date.now()-t1<16000){const s=await p.evaluate(()=>JSON.stringify({pressed:document.querySelector('[aria-pressed=true]').id,waiting:!!document.querySelector('.wait'),photo:!!dbg.plates.mason?.t,moving:!dbg.controls.enabled,near:dbg.camera.position.distanceTo({x:-4.35,y:-62.7,z:1.28})<1}));if(s!==last)console.log(calm,'+'+((Date.now()-t1)/1000).toFixed(1),s);last=s;await p.waitForTimeout(150)}
 await x.close()}
 await b.close();srv.close()});
