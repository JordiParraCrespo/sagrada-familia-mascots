// the page without live 3D: from the start, and when the graphics card gives up later
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');const root=path.join(__dirname,'out'),ty={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png'};
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url==='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)||global.broken&&/stone1/.test(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':ty[path.extname(f)]});r.end(fs.readFileSync(f))}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});let bad=0;const ok=(n,v,x='')=>{console.log(v?'ok  ':'BAD ',n,x);if(!v)bad++};
 for(const [name,W,H] of[['never had 3D',1200,700],['never had 3D, phone',390,800],['a file is missing',900,560],['gives up later',900,560]]){
  global.broken=/missing/.test(name);const p=await b.newPage({viewport:{width:W,height:H}});p.on('pageerror',e=>ok(name+': no page error',false,e.message.slice(0,200)));
  if(/never/.test(name))await p.addInitScript(()=>{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}});
  await p.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**',r=>r.fulfill({contentType:'text/javascript',body:fs.readFileSync(path.join(__dirname,'../../w/node_modules/three',r.request().url().split('three@0.170.0/')[1]))}));await p.route('https://fonts.*/**',r=>r.abort());
  await p.goto('http://localhost:'+srv.address().port+'/');
  if(/later/.test(name)){await p.waitForFunction('self.ready',null,{timeout:170000});await p.evaluate('dbg.set(.1)');await p.evaluate(()=>dbg.renderer.getContext().getExtension('WEBGL_lose_context').loseContext())}
  await p.waitForSelector('#still.on',{timeout:60000});await p.waitForTimeout(1500);
  ok(name+': says why',/photographs/.test(await p.textContent('#hint')),await p.textContent('#hint'));ok(name+': no loading box',!await p.isVisible('#load'));
  const a=await p.getAttribute('#still','src');await p.click('[data-v=mason]');await p.waitForTimeout(700);const c=await p.getAttribute('#still','src');ok(name+': buttons change the photograph',a!==c&&/mason/.test(c)&&await p.getAttribute('[data-v=mason]','aria-pressed')=='true'&&/#mason/.test(p.url()),a+' > '+c);
  ok(name+': photograph has loaded',await p.evaluate(()=>{const s=document.getElementById('still');return s.complete&&s.naturalWidth>1000}));
  const o=await p.evaluate(()=>[document.documentElement.scrollWidth>innerWidth,[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();return r.height<44||r.right>innerWidth||r.bottom>innerHeight}).length]);ok(name+': nothing overflows',!o[0]&&!o[1],o.join());
  await p.screenshot({path:path.join(__dirname,'album_'+name.replace(/\W+/g,'_')+'.png')});await p.close()}
 console.log(bad?bad+' problems':'all good');await b.close();srv.close()});
