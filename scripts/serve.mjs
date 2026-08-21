import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const __dirname=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(__dirname,'..','docs');
const port=Number(process.env.PORT||4173);
const types={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.xml':'application/xml; charset=utf-8','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.svg':'image/svg+xml','.txt':'text/plain; charset=utf-8','.md':'text/markdown; charset=utf-8'};
const server=http.createServer((req,res)=>{
  let u=new URL(req.url,'http://localhost');let rel=decodeURIComponent(u.pathname).replace(/^\/+/, '')||'index.html';
  if(rel.endsWith('/'))rel+='index.html';
  const fp=path.resolve(root,rel);
  if(!fp.startsWith(root)||!fs.existsSync(fp)||!fs.statSync(fp).isFile()){res.writeHead(404,{'content-type':'text/plain'});res.end('Not found');return;}
  res.writeHead(200,{'content-type':types[path.extname(fp).toLowerCase()]||'application/octet-stream','cache-control':'no-cache'});fs.createReadStream(fp).pipe(res);
});
server.listen(port,'127.0.0.1',()=>console.log(`TS Funeral Services local review: http://127.0.0.1:${port}/`));
