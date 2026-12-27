// local test server: serves the repo, runs api/*.js like Vercel, and fakes Upstash Redis
const http=require('http'),fs=require('fs'),path=require('path');
const ROOT=require('path').resolve(process.argv[2]||'.'),PORT=+process.argv[3]||8765;
// ---- fake redis ----
const kv=new Map(),exp=new Map(),z=new Map(),lists=new Map();
const alive=k=>{const e=exp.get(k);if(e&&e<Date.now()){kv.delete(k);lists.delete(k);z.delete(k);exp.delete(k);return false}return true};
function cmd(a){const [c,...r]=a;const C=c.toUpperCase();
  const k=r[0];alive(k);
  switch(C){
  case 'EXISTS':return kv.has(k)||lists.has(k)||z.has(k)?1:0;
  case 'SADD':{const st=kv.get(k) instanceof Set?kv.get(k):new Set();kv.set(k,st);let a=0;for(const m of r.slice(1))if(!st.has(m)){st.add(m);a++}return a}
  case 'SISMEMBER':return kv.get(k) instanceof Set&&kv.get(k).has(r[1])?1:0;
  case 'SCARD':return kv.get(k) instanceof Set?kv.get(k).size:0;
  case 'LPUSH':{const l=lists.get(k)||[];lists.set(k,l);for(const v of r.slice(1))l.unshift(v);return l.length}
  case 'LTRIM':{const l=lists.get(k);if(!l)return 'OK';const a=+r[1],b=+r[2];lists.set(k,l.slice(a,b<0?l.length+b+1:b+1));return 'OK'}
  case 'SMEMBERS':return kv.get(k) instanceof Set?[...kv.get(k)]:[];
  case 'HSET':{const h=kv.get(k) instanceof Map?kv.get(k):new Map();kv.set(k,h);let n=0;for(let i=1;i<r.length;i+=2){if(!h.has(r[i]))n++;h.set(r[i],String(r[i+1]))}return n}
 case 'HSETNX':{const h=kv.get(k) instanceof Map?kv.get(k):new Map();kv.set(k,h);if(h.has(r[1]))return 0;h.set(r[1],String(r[2]));return 1}
 case 'HGET':{const h=kv.get(k);return h instanceof Map&&h.has(r[1])?h.get(r[1]):null}
 case 'HLEN':{const h=kv.get(k);return h instanceof Map?h.size:0}
 case 'HGETALL':{const h=kv.get(k);return h instanceof Map?[...h].flat():[]}
 case 'HINCRBY':{const h=kv.get(k) instanceof Map?kv.get(k):new Map();kv.set(k,h);const v=(+h.get(r[1])||0)+(+r[2]);h.set(r[1],String(v));return v}
 case 'HDEL':{const h=kv.get(k);if(!(h instanceof Map))return 0;let n=0;for(const f of r.slice(1))if(h.delete(f))n++;return n}
 case 'SREM':{const st=kv.get(k);if(!(st instanceof Set))return 0;let n=0;for(const m of r.slice(1))if(st.delete(m))n++;return n}
 case 'GET':return kv.has(k)?kv.get(k):null;
  case 'GETDEL':{const v=kv.has(k)?kv.get(k):null;kv.delete(k);return v}
  case 'SET':{let nx=false,ex=null;for(let i=2;i<r.length;i++){const o=String(r[i]).toUpperCase();if(o==='NX')nx=true;if(o==='EX')ex=+r[++i];if(o==='PX')ex=r[++i]/1000}
    if(nx&&kv.has(k))return null;kv.set(k,String(r[1]));if(ex)exp.set(k,Date.now()+ex*1000);else exp.delete(k);return 'OK'}
  case 'DEL':{let n=0;for(const x of r){if(kv.delete(x)|lists.delete(x)|z.delete(x))n++}return n}
  case 'EXPIRE':{if(!kv.has(k)&&!lists.has(k)&&!z.has(k))return 0;exp.set(k,Date.now()+r[1]*1000);return 1}
  case 'ZADD':{let i=1,nx=false,gt=false,lt=false;while(['NX','GT','XX','LT'].includes(String(r[i]).toUpperCase())){const o=String(r[i]).toUpperCase();if(o==='NX')nx=true;if(o==='GT')gt=true;if(o==='LT')lt=true;i++}
    const m=z.get(k)||new Map();z.set(k,m);let add=0;for(;i<r.length;i+=2){const s=+r[i],mem=r[i+1];if(m.has(mem)){if(nx)continue;if(gt&&s<=m.get(mem))continue;if(lt&&s>=m.get(mem))continue}else add++;m.set(mem,s)}return add}
  case 'ZREM':{const m=z.get(k);if(!m)return 0;let n=0;for(const x of r.slice(1))if(m.delete(x))n++;return n}
  case 'ZSCORE':{const m=z.get(k);return m&&m.has(r[1])?String(m.get(r[1])):null}
  case 'ZCARD':return (z.get(k)||new Map()).size;
  case 'ZREMRANGEBYSCORE':{const m=z.get(k);if(!m)return 0;const lo=r[1]==='-inf'?-Infinity:+r[1],hi=+r[2];let n=0;for(const [mem,s] of m)if(s>=lo&&s<=hi){m.delete(mem);n++}return n}
  case 'ZRANGE':{const m=z.get(k);if(!m)return [];const a=[...m].sort((a,b)=>a[1]-b[1]).slice(+r[1],+r[2]<0?undefined:+r[2]+1);return r[3]?a.flatMap(e=>[e[0],String(e[1])]):a.map(e=>e[0])}
  case 'ZRANK':{const m=z.get(k);if(!m||!m.has(r[1]))return null;return [...m].sort((a,b)=>a[1]-b[1]).findIndex(e=>e[0]===r[1])}
  case 'ZREVRANK':{const m=z.get(k);if(!m||!m.has(r[1]))return null;return [...m].sort((a,b)=>b[1]-a[1]).findIndex(e=>e[0]===r[1])}
  case 'ZREVRANGE':{const m=z.get(k);if(!m)return [];const a=[...m].sort((a,b)=>b[1]-a[1]).slice(+r[1],+r[2]+1);return r[3]?a.flatMap(e=>[e[0],String(e[1])]):a.map(e=>e[0])}
  case 'ZREMRANGEBYRANK':return 0;
  case 'RPUSH':{const l=lists.get(k)||[];lists.set(k,l);l.push(...r.slice(1));return l.length}
  case 'LRANGE':{const l=lists.get(k)||[];const a=+r[1],b=+r[2];return l.slice(a,b<0?l.length+b+1:b+1)}
  case 'LPOP':{const l=lists.get(k);if(!l||!l.length)return null;const n=r[1]?+r[1]:1;const out=l.splice(0,n);return r[1]?out:out[0]}
  default:throw new Error('fake redis: '+C)}}
const RP=PORT+1;
http.createServer((q,s)=>{let b='';q.on('data',d=>b+=d);q.on('end',()=>{const cmds=JSON.parse(b);const out=cmds.map(c=>{try{return {result:cmd(c)}}catch(e){return {error:e.message}}});s.setHeader('Content-Type','application/json');s.end(JSON.stringify(out))})}).listen(RP);
process.env.ACCOUNT_FAKE='1';process.env.KV_REST_API_URL='http://127.0.0.1:'+RP;process.env.KV_REST_API_TOKEN='x';
// ---- app ----
const types={'.html':'text/html','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.webmanifest':'application/json'};
http.createServer(async(q,s)=>{const u=new URL(q.url,'http://x');
  if(u.pathname.startsWith('/api/')){const f=path.join(ROOT,'api','[name].js');Object.keys(require.cache).forEach(k=>{if(k.startsWith(ROOT))delete require.cache[k]});const h=require(f);
    q.query=Object.assign(Object.fromEntries(u.searchParams),{name:u.pathname.split('/')[2]});
    s.status=c=>{s.statusCode=c;return s};s.json=o=>{s.setHeader('Content-Type','application/json');s.end(JSON.stringify(o))};
    try{await h(q,s)}catch(e){console.error(e);s.statusCode=500;s.end('err')}return}
  let f=path.join(ROOT,u.pathname.endsWith('/')?u.pathname+'index.html':u.pathname);
  fs.readFile(f,(e,d)=>{if(e){s.statusCode=404;s.end('nf');return}s.setHeader('Content-Type',types[path.extname(f)]||'application/octet-stream');s.end(d)})}).listen(PORT,()=>console.log('up',PORT));
