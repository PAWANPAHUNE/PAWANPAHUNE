// node shoot.mjs <desktop|mobile> <fps> <outDir> [t1,t2,...]  renders frames (or only the given times)
import {chromium} from 'playwright';import http from 'http';import fs from 'fs';import path from 'path';
const [,,kind,fps,dir,ts]=process.argv,m=kind==='mobile';fs.mkdirSync(dir,{recursive:true});
const mime={'.html':'text/html','.js':'text/javascript','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const f=path.join(import.meta.dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
const b=await chromium.launch({args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']});
const size=m?{width:900,height:1290}:{width:1600,height:960};
const open=async()=>{const p=await b.newPage({viewport:size});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',c=>c.type()==='error'&&console.log(c.text()));await p.goto(`http://127.0.0.1:${srv.address().port}/hero.html${m?'?m':''}`);await p.waitForFunction('window.ready');return p};
const p0=await open(),D=await p0.evaluate('DUR');
const times=ts?ts.split(',').map(Number):Array.from({length:Math.round(D*fps)},(_,i)=>i/fps);
const pages=[p0,...(ts?[]:await Promise.all([open(),open(),open()]))];
await Promise.all(pages.map(async(p,k)=>{for(let i=k;i<times.length;i+=pages.length){await p.evaluate(t=>seek(t),times[i]);await p.screenshot({path:`${dir}/${String(i).padStart(4,'0')}.png`})}}));
console.log(times.length,'frames');await b.close();srv.close();
