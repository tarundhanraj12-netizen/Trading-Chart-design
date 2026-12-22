/* Test for local-app/shim.js picking up trades that server.py adds while the app is open (T-40, 18 Dec 2026).
   node tests/mac_app/shim_pull.test.js */
const fs=require("fs"),path=require("path"),vm=require("vm"),assert=require("assert");
const src=fs.readFileSync(path.join(__dirname,"..","..","local-app","shim.js"),"utf8");
let server={"trades/t1":{date:"2026-12-15",asset:"EURUSD"},"settings/app":{a:1}};const posts=[],timers=[];
const fetch=(u,o)=>{if(o&&o.method==="POST"){const b=JSON.parse(o.body);posts.push([u,b]);if(u==="/api/delete")delete server[b.path];if(u==="/api/set")server[b.path]=b.data;return Promise.resolve({ok:true,json:async()=>({ok:true})})}
  return Promise.resolve({ok:true,json:async()=>JSON.parse(JSON.stringify(server))})};
const window={};const ctx={window,fetch,localStorage:{getItem:()=>"1",setItem(){}},setInterval:(f,ms)=>{timers.push([f,ms]);return 1},console,btoa:s=>Buffer.from(s,"binary").toString("base64")};
vm.createContext(ctx);vm.runInContext(src,ctx);
const tick=()=>new Promise(r=>setTimeout(r,10));
(async()=>{
  const db=await window.claude.use("db");let seen=[];
  db.collection("trades").onSnapshot(s=>{seen=JSON.parse(JSON.stringify(s.docs.map(d=>d.id)))});
  await tick();
  assert.deepStrictEqual(seen,["t1"]);
  assert.ok(timers.some(([,ms])=>ms===30000),"pulls every 30 s");
  server["trades/ct-501"]={date:"2026-12-17",asset:"XAUUSD"};
  server["trades/t1"]={date:"2026-12-15",asset:"CHANGED ON SERVER"};
  server["weeks/2026-12-14"]={plans:{}};
  assert.strictEqual(await window.SFP_PULL(),1);
  assert.deepStrictEqual(seen,["ct-501","t1"]);
  assert.strictEqual((await db.doc("trades/t1").get()).data().asset,"EURUSD","a trade the app holds is not replaced");
  assert.strictEqual((await db.doc("weeks/2026-12-14").get()).exists,false,"only trades are pulled");
  await db.doc("trades/ct-501").delete();
  server["trades/ct-501"]={date:"2026-12-17",asset:"XAUUSD"};   // as if the pull raced the delete
  assert.strictEqual(await window.SFP_PULL(),0);
  assert.deepStrictEqual(seen,["t1"]);
  console.log("shim pull: ok");
})().catch(e=>{console.error(e);process.exit(1)});
