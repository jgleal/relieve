// Offline mode. The page is always asked to the network first, so with a connection the app
// opens at its latest version; without one it opens from this device. Versioned files (?v=)
// never change, so they are served from the cache. VERSION must match the ?v= of index.html
// (a test checks it): a new version precaches the new shell and drops the old one.
const VERSION='20261216b';
const SHELL=`relieve-shell-${VERSION}`;
// Detail tiles (~25 MB) do not change between app versions: their own cache survives updates.
// Bump it only if the tiles are regenerated.
const TILES='relieve-tiles-v1';
const V=`?v=${VERSION}`;
const SHELL_FILES=['./','index.html',`style.css${V}`,`app.js${V}`,`core.js${V}`,`data.js${V}`,`places.js${V}`,'manifest.webmanifest',
 'assets/favicon.svg','assets/icon-192.png','assets/apple-touch-icon.png',
 ...['natural','terrain','original','corrected'].flatMap(b=>['world','iberia'].map(s=>`assets/${b}-${s}.webp`)),
 'assets/corrected-aguas-world.webp','assets/mudo-iberia.webp'];
const grid=(dir,cols,rows)=>Array.from({length:cols*rows},(_,n)=>`assets/${dir}/${n%cols}-${Math.floor(n/cols)}.webp`);
const TILE_FILES=[...grid('natural/world',8,6),...grid('terrain/world',8,6),...grid('terrain/iberia',4,4)];
const url=f=>new URL(f,self.registration.scope).href;

self.addEventListener('install',e=>{
 // cache:'reload' skips the HTTP cache, so an update never stores a stale copy.
 e.waitUntil(caches.open(SHELL).then(c=>c.addAll(SHELL_FILES.map(f=>new Request(url(f),{cache:'reload'})))).then(()=>self.skipWaiting()));
});
self.addEventListener('activate',e=>{
 e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('relieve-')&&k!==SHELL&&k!==TILES).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
});

async function fromNetworkFirst(req){
 const cache=await caches.open(SHELL);
 try{
  // A slow connection should not keep the app from opening: after 4 s, use the saved copy.
  const res=await Promise.race([fetch(req),new Promise((_,no)=>setTimeout(()=>no(new Error('timeout')),4000))]);
  if(res.ok)cache.put(url('./'),res.clone());
  return res;
 }catch{return (await cache.match(url('./')))||(await caches.match(req))||Response.error();}
}
async function fromCacheFirst(req){
 const hit=await caches.match(req);if(hit)return hit;
 const res=await fetch(req);
 if(res.ok){const tile=/\/assets\/(natural|terrain)\//.test(req.url);(await caches.open(tile?TILES:SHELL)).put(req,res.clone());}
 return res;
}
self.addEventListener('fetch',e=>{
 const req=e.request;if(req.method!=='GET'||new URL(req.url).origin!==location.origin)return;
 e.respondWith(req.mode==='navigate'?fromNetworkFirst(req):fromCacheFirst(req));
});

// The page asks for the detail tiles once the app is ready; progress is reported back to it.
// Interrupted downloads resume next time, since tiles already saved are skipped.
let filling=null;
async function fillTiles(){
 const cache=await caches.open(TILES),todo=[];
 for(const f of TILE_FILES)if(!(await cache.match(url(f))))todo.push(f);
 const report=async done=>{for(const c of await self.clients.matchAll())c.postMessage({type:'offline',done,total:TILE_FILES.length});};
 let done=TILE_FILES.length-todo.length;await report(done);
 for(const f of todo){try{const res=await fetch(url(f));if(res.ok){await cache.put(url(f),res);done++;}}catch{break;}await report(done);}
}
self.addEventListener('message',e=>{if(e.data==='fill-tiles'){filling??=fillTiles().finally(()=>filling=null);e.waitUntil(filling);}});
