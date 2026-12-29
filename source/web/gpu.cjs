// the parts that matter on a real graphics card: hidden reflections, speed control on imagined machines, memory on phones
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');const root=path.join(__dirname,'out'),ty={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png'};
let bad=0;const ok=(n,v,x='')=>{console.log(v?'ok  ':'BAD ',n,x);if(!v)bad++};
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url==='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':ty[path.extname(f)]});r.end(fs.readFileSync(f))}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const open=async o=>{const c=await b.newContext({reducedMotion:'reduce',...o}),p=await c.newPage();p.on('pageerror',e=>ok('no page error',false,e.message.slice(0,200)));p.on('console',m=>{if(/WebGL|GL_INVALID|shader|THREE/i.test(m.text())&&!/ReadPixels|GPU stall/.test(m.text()))ok('no graphics warning',false,m.text().slice(0,300))});
  await p.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**',r=>r.fulfill({contentType:'text/javascript',body:fs.readFileSync(path.join(__dirname,'../../w/node_modules/three',r.request().url().split('three@0.170.0/')[1]))}));await p.route('https://fonts.*/**',r=>r.abort());
  await p.goto('http://localhost:'+srv.address().port+'/');await p.waitForFunction('self.ready',null,{timeout:170000});return p};
 const jobs=[async()=>{ // reflections
  const p=await open({viewport:{width:900,height:560}});await p.evaluate('dbg.set(.1)');
  for(const [v,want] of [['plaza',1],['mason',0],['facade',0],['beam',0],['crown',0],["city",1],['plaza',1]]){const r=await p.evaluate(async v=>{const R=dbg.renderer;if(!R.real){R.real=R.setRenderTarget.bind(R);R.mirrored=0;R.setRenderTarget=(t,...a)=>{if(t&&t.texture===dbg.pond().wet.uniforms.tMirror.value)R.mirrored++;return R.real(t,...a)}}dbg.go(v);const n=()=>new Promise(r=>requestAnimationFrame(r)),count=()=>{R.mirrored=0;dbg.draw();return R.mirrored};const first=count();for(let i=0;i<12;i++)await n();return {seen:dbg.pond().seen,first,later:count()}},v);
   ok(v+': reflection '+(want?'drawn':'not drawn'),want?r.seen&&r.later===1:r.later===0,JSON.stringify(r))}
  await p.context().close()},
 async()=>{ // imagined machines: seconds for one frame as a function of sharpness
  const p=await open({viewport:{width:900,height:600},deviceScaleFactor:2});
  const run=(f,secs)=>p.evaluate(([f,secs])=>{const time=eval(f);let t=0,log=[],last;while(t<secs){const r=dbg.ratio()[0],d=time(r,t);dbg.steady(d);t+=d;if(dbg.ratio()[0]!==last){last=dbg.ratio()[0];log.push(t.toFixed(0)+'s:'+last.toFixed(2))}}return {at:dbg.ratio(),log:log.join(' ')}},[f,secs]);
  const fresh=()=>p.evaluate(()=>{dbg.set(dbg.ratio()[1]);dbg.go('plaza');dbg.scene.children.forEach(o=>{if(o.renderOrder===20)o.visible=true})});
  await fresh();let r=await run('()=>1/60',30);ok('fast machine stays sharp',r.at[0]===2&&r.at[4],r.log);
  await fresh();r=await run('r=>.006+.070*(r/2)**2',40);ok('slow with pixels: fewer until it runs',r.at[0]<2&&r.at[0]>=1&&.006+.070*(r.at[0]/2)**2<1/26,r.log);
  await fresh();r=await run('r=>.055+.004*(r/2)**2',40);ok('slow with everything else: stays sharp',r.at[0]===2&&!r.at[4],r.log);
  await fresh();r=await run('(r,t)=>t<6?.06+.03*(r/2)**2*(t<3?1:.5):1/60',120);ok('a busy start is forgotten',r.at[0]===2,r.log);
  await fresh();r=await run('r=>.003+.012*(r/2)**2+(Math.random()<.2?.12:0)',40);ok('hiccups do not matter',r.at[0]===2,r.log);
  await fresh();r=await run('r=>.02+.4*(r/2)**2',60);ok('very slow machine stops at half',r.at[0]===1,r.log+' '+r.at.join());
  await p.context().close()},
 async()=>{ // a phone
  const p=await open({viewport:{width:390,height:800},hasTouch:true,isMobile:true,deviceScaleFactor:3});await p.evaluate('dbg.set(.4)');await p.waitForFunction("Object.values(dbg.plates).filter(p=>p.t).length>3",null,{timeout:120000});await p.evaluate(async()=>{dbg.go('beam');for(let i=0;i<6;i++)await new Promise(r=>requestAnimationFrame(r));});
  const w=await p.evaluate(()=>Object.values(dbg.plates).filter(p=>p.t).map(p=>[p.name,p.t.image.width,Math.round(p.foc),p.t.image instanceof HTMLCanvasElement,!!dbg.renderer.properties.get(p.t).__webglInit]));ok('phone lets go of its copies',w.some(x=>x[3])&&w.filter(x=>x[3]&&x[4]).every(x=>x[1]===0)&&w.every(x=>x[2]>200),JSON.stringify(w));await p.context().close()}];
 await Promise.all(jobs.map(j=>j().catch(e=>ok('test ran',false,e.message.slice(0,300)))));
 console.log(bad?bad+' problems':'all good');await b.close();srv.close()});
