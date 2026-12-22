// m31_import.js <candidate.html>: M31 (T-45) trades from a CSV into the Journal.
//  A cTrader-style export: header time zone (UTC+5:30), INR, quoted thousands, "0.50 Lots", partial closes of one position merged,
//    overlapping positions on one market and side merged (ids ct-<lowest>), New York times, weighted entry/exit, a bad row skipped
//  B semicolon file with decimal commas, dd.mm.yyyy, no zone in the header -> the zone picked (India, UTC, New York)
//  C the Journal tab: open, pick a file, preview, statuses (already imported / new), Add saves only new trades with the journal's
//    fields, existing trades unchanged; the same file again adds nothing; Close; 0 page errors
//  F (M33, T-47) futures prop export: joined headers, offsets in the times, month/day told apart with no day over 12, contract roots
//    mapped (MES US500, MCL USOIL, 6E EURUSD, 6J USDJPY turned round), PnL before fees, ids px-<lowest>, $ column filled
"use strict";
const fs=require("fs");const {open,suite}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m31_import.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m31_import");
const CT=['ID,Symbol,Opening Direction,Opening Time (UTC+5:30),Closing Time (UTC+5:30),Entry Price,Closing Price,Closing Quantity,Gross INR,Commissions,Swap,Net INR,Balance',
'101,XAUUSD,Buy,17/12/2026 18:31:05.120,17/12/2026 19:40:00.000,4320.50,4331.10,0.50 Lots,"1,200.00",-40.00,0.00,"1,160.00",101160',
'101,XAUUSD,Buy,17/12/2026 18:31:05.120,17/12/2026 20:10:00.000,4320.50,4335.00,0.50 Lots,"1,450.00",-40.00,0.00,"1,410.00",102570',
'102,XAUUSD,Buy,17/12/2026 19:05:00.000,17/12/2026 20:15:00.000,4318.00,4336.00,1.00 Lots,"3,600.00",-80.00,0.00,"3,520.00",106090',
'103,EURUSD,Sell,18/12/2026 13:00:00.000,18/12/2026 14:00:00.000,1.08500,1.08400,1.00 Lots,"8,300.00",-50.00,0.00,"8,250.00",114340',
'bad,,Buy,18/12/2026 13:00:00,18/12/2026 14:00:00,1,1,1,0,0,0,0,0'].join("\r\n");
const EU=['Position;Instrument;Direction;Open time;Close time;Open price;Close price;Volume;Net profit (EUR)',
'7;NAS100;Sell;02.12.2026 15:35;02.12.2026 16:05;21.450,5;21.400,0;2;"1.030,25"',
'8;GOLD;Buy;03.12.2026 09:00;03.12.2026 10:00;4.100,10;4.095,00;1;-102,00'].join("\n");
const FUT=['\ufeffId,ContractName,EnteredAt,ExitedAt,EntryPrice,ExitPrice,Fees,PnL,Size,Type,TradeDay,TradeDuration,Commissions',
'501,6EZ6,12/02/2026 16:00:00 +05:30,12/02/2026 16:40:00 +05:30,1.080000000,1.081000000,5.0000,-250.000000000,2,Short,12/02/2026 00:00:00 -06:00,00:40:00.00,2.0000',
'502,6JZ6,12/10/2026 12:00:00 +05:30,12/10/2026 12:50:00 +05:30,0.006400000,0.006396000,5.0000,-100.000000000,2,Long,12/10/2026 00:00:00 -06:00,00:50:00.00,2.0000',
'503,MESZ6,12/11/2026 22:30:00 +05:30,12/11/2026 23:00:00 +05:30,6900.000000000,6910.000000000,1.0000,-100.000000000,2,Short,12/11/2026 00:00:00 -06:00,00:30:00.00,1.0000',
'504,MESZ6,12/11/2026 22:40:00 +05:30,12/11/2026 23:00:00 +05:30,6905.000000000,6910.000000000,0.5000,-25.000000000,1,Short,12/11/2026 00:00:00 -06:00,00:20:00.00,0.5000',
'505,MCLF7,12/03/2026 07:00:00 +05:30,12/03/2026 20:00:00 +05:30,80.500000000,79.000000000,1.0000,150.000000000,1,Short,12/03/2026 00:00:00 -06:00,13:00:00.00,0.5000'].join("\r\n");
(async()=>{
  const P=await open(HTML,{view:"week",mutDb:s=>{s["trades/ct-103"]={date:"2026-12-18",week:"2026-12-14",asset:"EURUSD",side:"short",time:"02:30",entry:"",stop:"",exit:"",r:"",usd:"",note:"",tags:[],by:"ctrader"};s["trades/ct-999"]={date:"2026-12-01",week:"2026-12-01",asset:"US30",side:"long",time:"08:00",entry:"",stop:"",exit:"",r:"",usd:"",note:"",tags:[],by:"ctrader"}}});
  const J=(t,z)=>P.ev("JSON.parse(JSON.stringify(jiParse("+JSON.stringify(t)+","+JSON.stringify(z)+")))");
  // A
  {const R=J(CT,"local");ok(!R.err&&R.tz===330&&R.tzFrom==="header"&&R.ccy==="INR"&&R.dmy===true,"A1 zone UTC+5:30 and INR from the header, day/month dates",[R.err,R.tz,R.ccy,R.dmy]);
    ok(R.trades.length===2,"A2 four rows -> two trades",R.trades.map(t=>t.id));const a=R.trades[0],b=R.trades[1];
    ok(a.id==="ct-101"&&a.sym==="XAUUSD"&&a.side==="long"&&JSON.stringify(a.positions)==='["101","102"]',"A3 partial closes of 101 and the overlapping 102 are one trade, id ct-101",a);
    ok(a.open==="2026-12-17 08:01"&&a.close==="2026-12-17 09:45","A4 New York times (18:31 IST = 08:01 NY)",[a.open,a.close]);
    ok(Math.abs(a.entry-4319.25)<1e-6&&Math.abs(a.exit-4334.525)<1e-6&&a.net===6090&&a.volume===2,"A5 entry and exit weighted by size, net summed, volume 2 lots",a);
    ok(b.id==="ct-103"&&b.side==="short"&&b.open==="2026-12-18 02:30"&&b.net===8250,"A6 the EURUSD short on its own",b);
    ok(R.skipped.length===1&&R.skipped[0].n===6&&/symbol/.test(R.skipped[0].why),"A7 the row with no symbol is skipped and named",R.skipped)}
  // B
  {let R=J(EU,"+330");ok(!R.err&&R.ccy==="EUR"&&R.dmy===true&&R.tzFrom==="","B1 semicolons, EUR, no zone in the header",[R.err,R.ccy,R.tzFrom]);
    ok(R.trades.length===2&&R.trades[0].sym==="US100"&&R.trades[1].sym==="XAUUSD","B2 NAS100 -> US100, GOLD -> XAUUSD",R.trades.map(t=>t.sym));
    ok(R.trades[0].entry===21450.5&&R.trades[0].exit===21400&&R.trades[0].net===1030.25&&R.trades[1].net===-102,"B3 decimal commas and dot thousands",R.trades.map(t=>[t.entry,t.exit,t.net]));
    ok(R.trades[0].id==="ct-7"&&R.trades[0].open==="2026-12-02 05:05","B4 India picked: 15:35 IST = 05:05 NY",R.trades[0].open);
    R=J(EU,"utc");ok(R.trades[0].open==="2026-12-02 10:35","B5 UTC picked: 15:35 UTC = 10:35 NY",R.trades[0].open);
    R=J(EU,"ny");ok(R.trades[0].open==="2026-12-02 15:35","B6 New York picked: unchanged",R.trades[0].open);
    R=J("Symbol,Price\nEURUSD,1.1","local");ok(/Couldn.t find the columns/.test(R.err),"B7 a file without the columns says so",R.err)}
  // F futures prop export (M33)
  {const R=J(FUT,"local");ok(!R.err&&R.dmy===false&&R.ccy==="USD"&&R.fut===true,"F1 month/day read from the dates' spread, USD, futures",[R.err,R.dmy,R.ccy,R.fut]);
    ok(R.trades.length===4,"F2 five rows -> four trades (the two overlapping MES shorts are one)",R.trades.map(t=>t.id));
    const by=k=>R.trades.find(t=>t.id===k)||{};const e=by("px-501"),j=by("px-502"),m=by("px-503"),c=by("px-505");
    ok(e.sym==="EURUSD"&&e.side==="short"&&e.open==="2026-12-02 05:30"&&e.gross===-250&&e.comm===5&&e.net===-255,"F3 6EZ6 -> EURUSD short, 16:00 IST = 05:30 NY, net = PnL - fees",e);
    ok(j.sym==="USDJPY"&&j.side==="short"&&Math.abs(j.entry-1/0.0064)<1e-3&&j.inv===true&&j.fside==="long","F4 a long 6JZ6 is a short USDJPY, prices turned round",j);
    ok(m.sym==="US500"&&JSON.stringify(m.positions)==='["503","504"]'&&m.net===-126.5&&m.volume===3,"F5 MES scale-in: one US500 trade, net summed",m);
    ok(c.sym==="USOIL"&&c.side==="short"&&c.contracts.join()==="MCLF7","F6 MCLF7 -> USOIL",c);
    const d=P.ev("JSON.parse(JSON.stringify(jiDoc(jiParse("+JSON.stringify(FUT)+",'local').trades.find(t=>t.inv),'USD','t')))");
    ok(d.usd==="-105"&&d.note==="From CSV (6JZ6 long, recorded as USDJPY short): closed 10 Dec 02:20 New York, net -105.00 USD"&&d.csv.futures[0].c==="6JZ6"&&d.csv.futures[0].entry===0.0064,"F7 $ filled; the note and csv block keep the contract, its side and prices",d)}
  // C UI
  {ok(P.$("#main .jimp.closed [data-ji=open]"),"C1 the Journal tab offers the import");await P.click(P.$("#main [data-ji=open]"));
    const inp=P.$("#main [data-ji-file]");ok(!!inp,"C2 a file picker");
    const before=JSON.stringify(Object.keys(P.claude.store).filter(k=>k.startsWith("trades/")).sort().map(k=>[k,P.claude.store[k]]));
    const CT2=CT+"\r\n104,US30,Buy,16/12/2026 19:00:00.000,16/12/2026 19:30:00.000,48000,48050,1 Lots,500.00,-10,0,490.00,1";
    const f=new P.w.File([CT2],"History.csv",{type:"text/csv"});Object.defineProperty(inp,"files",{value:[f]});await P.fire(inp,"change");
    const rows=P.$$("#main .jimp tbody tr").map(r=>[...r.cells].map(c=>c.textContent));ok(rows.length===3,"C3 preview lists 3 trades",rows);
    const stv=rows.map(r=>r[8]);ok(stv.join("|")==="New|New|Already imported","C3 statuses",stv);
    ok(/3 trades found, 2 new, 1 already in your journal, 1 row skipped/.test(P.$("#main .jimp .jim").textContent),"C3 summary line",P.$("#main .jimp .jim").textContent);
    ok(/UTC\+5:30, from the file/.test(P.$("#main .jimp").textContent)&&!P.$("#main [data-ji-tz]"),"C3 zone from the file, no picker");
    ok(P.$("#main [data-ji=add]").textContent==="Add 2 trades to the Journal","C4 the button counts the new ones");
    ok(Object.keys(P.claude.store).filter(k=>k.startsWith("trades/")).length===JSON.parse(before).length,"C4 nothing saved before Add");
    await P.click(P.$("#main [data-ji=add]"));await new Promise(r=>setTimeout(r,300));
    const st=P.claude.store,x=st["trades/ct-101"],y=st["trades/ct-104"];
    ok(x&&y&&st["trades/ct-103"].by==="ctrader","C5 the two new trades saved, the imported one not again",Object.keys(st).filter(k=>k.startsWith("trades/ct")));
    ok(x&&x.date==="2026-12-17"&&x.week==="2026-12-14"&&x.asset==="XAUUSD"&&x.side==="long"&&x.time==="08:01"&&x.entry==="4319.25"&&x.exit==="4334.525"&&x.stop===""&&x.r===""&&x.usd===""&&x.by==="csv","C5 journal fields (INR net leaves $ empty)",x);
    ok(x&&x.note==="From CSV: closed 17 Dec 09:45 New York, net +6,090.00 INR, 2 positions (scaled in)"&&x.csv.ccy==="INR"&&x.csv.net===6090,"C5 note and csv block",x&&x.note);
    const after=Object.keys(st).filter(k=>k.startsWith("trades/")&&!["trades/ct-101","trades/ct-104"].includes(k)).sort().map(k=>[k,st[k]]);ok(JSON.stringify(after)===before,"C6 existing trades unchanged");
    ok(/Added 2 trades to your journal/.test(P.d.body.textContent),"C6 the message says how many");ok(P.$("#main .jimp.closed"),"C6 the panel closes");
    await P.click(P.$("#main [data-ji=open]"));const f2=new P.w.File([CT],"again.csv",{type:"text/csv"});const i2=P.$("#main [data-ji-file]");Object.defineProperty(i2,"files",{value:[f2]});await P.fire(i2,"change");
    ok(!P.$("#main [data-ji=add]")&&/Nothing new to add/.test(P.$("#main .jimp").textContent),"C7 importing the same file again adds nothing");
    await P.click(P.$("#main [data-ji=close]"));ok(P.$("#main .jimp.closed"),"C7 Close");ok(!P.errs.length,"no page errors",P.errs)}
  P.close();end()})().catch(e=>{console.log("CRASH "+e.stack);process.exit(1)});
