/* node studio/render.mjs <scene>[,<scene>] [--still t] [--from a --to b] [--out dir]
   Needs Chrome and puppeteer-core. Set CHROME and PUPPETEER to point somewhere else. */
import {createRequire} from 'node:module';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath,pathToFileURL} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),req=createRequire(import.meta.url);
const P=req(process.env.PUPPETEER||'puppeteer-core');
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1]};
const out=path.resolve(arg('out','frames'));const conf=JSON.parse(fs.readFileSync(path.join(here,'scenes.json'),'utf8'));
const b=await P.launch({executablePath:process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,protocolTimeout:600000,args:['--allow-file-access-from-files','--use-angle=d3d11','--ignore-gpu-blocklist','--enable-gpu']});
try{for(const name of process.argv[2].split(',')){const c={spp:8,tile:256,shutter:.5,frames:96,fps:14,...conf[name]};if(arg('spp'))c.spp=+arg('spp');
 const p=await b.newPage();p.on('pageerror',e=>console.error(String(e)));p.on('console',m=>m.type()==='error'&&console.error(m.text()));
 await p.goto(pathToFileURL(path.join(here,'index.html')).href);
 const rd=f=>f?fs.readFileSync(path.join(here,'shaders',f),'utf8'):null;
 await p.evaluate(o=>init(o),{...c,scene:c.scene||name,common:rd('common.glsl'),shader:c.shader?rd(c.shader)+(c.object?rd(c.object):''):null,copy:JSON.parse(fs.readFileSync(path.join(here,'copy.json'),'utf8'))});
 const still=arg('still');const dir=path.join(out,name);fs.mkdirSync(dir,{recursive:true});const t0=Date.now();
 const list=still!==undefined?still.split(',').map(Number).map(t=>[t,path.join(out,`${name}-${t}.png`)]):Array.from({length:c.frames},(_,i)=>[i/c.frames,path.join(dir,String(i).padStart(4,'0')+'.png')]).slice(+arg('from',0),+arg('to',c.frames));
 for(const[t,f]of list){if(still===undefined&&fs.existsSync(f)&&!process.argv.includes('--force'))continue;fs.writeFileSync(f,Buffer.from(await p.evaluate(t=>frame(t),t),'base64'))}
 console.log(name,list.length,'frames',((Date.now()-t0)/1000/list.length).toFixed(2),'s each');await p.close()}}finally{await b.close()}
