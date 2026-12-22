// node shoot.mjs <scene[:id]> <desktop|phone> <fps> <outDir> [times]   renders one scene to PNG frames
import {chromium} from 'playwright';import http from 'http';import fs from 'fs';import path from 'path';
const [,,sc,kind,fps,dir,ts]=process.argv,[s,id]=sc.split(':');fs.mkdirSync(dir,{recursive:true});
const mime={'.html':'text/html','.js':'text/javascript','.json':'application/json','.woff2':'font/woff2','.wasm':'application/wasm'};
const srv=http.createServer((q,r)=>{const f=path.join(import.meta.dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const b=await chromium.launch({args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1692,height:1040}});p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});p.on('console',c=>c.type()==='error'&&console.log(c.text().slice(0,300)));
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?s=${s}${id?'&id='+id:''}${kind==='phone'?'&phone':''}`);await p.waitForFunction('window.ready',null,{timeout:60000});
const [W,H]=await p.evaluate('SIZE'),D=await p.evaluate('DUR');await p.setViewportSize({width:W,height:H});
const T=ts==='still'?[await p.evaluate('STILL')]:ts?ts.split(',').map(Number):Array.from({length:Math.round(D*fps)},(_,i)=>i/fps);const t0=Date.now();
for(let i=0;i<T.length;i++){await p.evaluate(t=>seek(t),T[i]);await p.screenshot({path:`${dir}/${String(i).padStart(4,'0')}.png`})}
console.log(sc,kind,T.length,'frames',((Date.now()-t0)/T.length).toFixed(0)+'ms each',JSON.stringify(await p.evaluate('[window.LEFT,window.LAST]')));await b.close();srv.close();
