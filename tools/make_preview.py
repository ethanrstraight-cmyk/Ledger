# Builds the design preview: a copy of index.html filled with made-up sample data (no real data), no network access.
# Usage: python3 tools/make_preview.py index.html <out.html>, then publish <out.html> as the "Ledger Design Preview" artifact.
import sys,re
src,out=sys.argv[1],sys.argv[2]
s=open(src).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
DEMO=r"""
/* ---------- design preview: made-up sample data ---------- */
function DEMO(){const T=new Date(),dd=n=>ymd(new Date(T.getFullYear(),T.getMonth(),T.getDate()-n)),mo=(m,d)=>{const x=new Date(T.getFullYear(),T.getMonth()-m,d);return ymd(x)},u=Date.now()-864e5*40;let n=0;
const it=(name,amt,cat,o)=>Object.assign({name,qty:1,amt,cat,taxed:/Dining|Household|Entertainment|Clothing/.test(cat)},o||{});
const tx=(date,merchant,items,pay,o)=>Object.assign({id:'d'+(n++),u,date,time:'',merchant,items,mode:items.some(i=>i.taxed)?'items':'none',rate:5,manual:0,note:'',saved:0,fuel:null,pay},o||{});
const cats=['Groceries','Dining','Household','Transport > Gas','Transport > Parking','Health','Entertainment','Bills > Phone','Bills > Streaming','Clothing','Adult > Alcohol','Transfers > Reimbursement','Transfers > Refund','Transfers > Credit card payment','Other'];
const X=[];for(let m=5;m>=0;m--){const L=m?28:T.getDate();const day=d=>mo(m,Math.min(d,L));
X.push(tx(day(2),'Superstore',[it('Milk 2L',5.49,'Groceries'),it('Bread',3.29,'Groceries'),it('Chicken breast',14.87,'Groceries'),it('Bananas',2.11,'Groceries'),it('Paper towel',9.99,'Household')],'Visa'));
X.push(tx(day(5),'Shell',[it('Regular gas',52.4+m,'Transport > Gas')],'Visa',{fuel:{l:36.2,ppl:1.449,grade:'Regular'}}));
X.push(tx(day(8),'Tim Hortons',[it('Coffee',2.49,'Dining'),it('Bagel',3.19,'Dining')],'Debit'));
X.push(tx(day(11),'Costco',[it('Eggs 24',9.99,'Groceries'),it('Strawberries',7.49,'Groceries'),it('Laundry soap',21.99,'Household',{who:'Mom'}),it('Sour Patch Kids',6.49,'Groceries')],'Visa'));
X.push(tx(day(14),'Cineplex',[it('Movie ticket',14.99,'Entertainment'),it('Popcorn',9.25,'Entertainment')],'Visa'));
X.push(tx(day(17),'Rogers',[it('Phone plan',55,'Bills > Phone')],'Visa'));
X.push(tx(day(20),'Shoppers',[it('Vitamins',18.99,'Health'),it('Shampoo',8.49,'Household')],'Debit'));
X.push(tx(day(23),'Boston Pizza',[it('Pizza',21.5,'Dining'),it('Wings',16,'Dining')],'Visa'));
if(m%2)X.push(tx(day(25),'Old Navy',[it('Jeans',39.99,'Clothing'),it('T-shirt',12,'Clothing')],'Visa'));
if(m<3)X.push(tx(day(26),'Liquor Depot',[it('Wine',18.99,'Adult > Alcohol')],'Debit'));
X.push(tx(day(27),'Netflix',[it('Netflix',16.49,'Bills > Streaming')],'Visa'));}
X.push(tx(dd(3),'Mom',[it('Paid back',-21.99,'Transfers > Reimbursement')],'TD chequing'));
const dt=X.filter(t=>t.date<=ymd(T));
const ph=(sym,p0,days)=>{const a=[];let p=p0;for(let i=days;i>=0;i-=1){const d=dd(i),w=new Date(d+'T12:00').getDay();if(w===0||w===6)continue;p*=1+Math.sin(i*1.7+sym.length)*0.008+0.0012;a.push([d,Math.round(p*100)/100])}return a};
const H=[{sym:'VFV',name:'Vanguard S&P 500 Index ETF',cur:'CAD',ex:'TSX',acct:'TFSA',p0:142},{sym:'XEQT',name:'iShares Core Equity ETF',cur:'CAD',ex:'TSX',acct:'TFSA',p0:31},{sym:'TD',name:'Toronto-Dominion Bank',cur:'CAD',ex:'TSX',acct:'RRSP',p0:84}].map((h,k)=>{const P=ph(h.sym,h.p0,120),last=P[P.length-1];
return{id:'h'+k,sym:h.sym,name:h.name,cur:h.cur,ex:h.ex,acct:h.acct,lnf:1,px:last[1],pd:last[0],ph:P,lots:[{id:'l'+k+'a',date:P[5][0],sh:k===1?20:2,px:P[5][1],fee:0},{id:'l'+k+'b',date:P[60][0],sh:k===1?10:1,px:P[60][1],fee:0}],sells:[],auto:k===1?{amt:100,fq:'2w',next:dd(-6),on:true}:null,u}});
const pay=(d,h,ot,vpM)=>{const hrs=[{l:'Regular',h,r:19.5}].concat(ot?[{l:'Overtime',h:ot,r:29.25}]:[]),g=hrs.reduce((a,x)=>a+x.h*x.r,0)+(vpM==='out'?Math.round(g4(h)*100)/100:0);
const ded=[{n:'Income tax',a:Math.round(g*.11*100)/100},{n:'CPP',a:Math.round(g*.0595*100)/100},{n:'EI',a:Math.round(g*.0164*100)/100}],net=g-ded.reduce((a,x)=>a+x.a,0);
return{id:'i'+d,u,date:d,k:'pay',from:'Northside Hardware',amt:Math.round(net*100)/100,acct:'a1',note:'',ph:{hrs,ded,vp:{a:Math.round(g4(h)*100)/100,m:vpM}}}};
function g4(h){return h*19.5*.04}
const inc=[];for(let i=12;i>=0;i--){const d=dd(i*14+2);if(d>ymd(T))continue;inc.push(pay(d,70+(i%3)*4,i%4?0:5,i===4?'out':'bank'))}
inc.push({id:'ie1',u,date:dd(9),k:'et',from:'Grandma',amt:50,acct:'a1',note:'Birthday'});inc.push({id:'ie2',u,date:dd(40),k:'cash',from:'Babysitting',amt:60,acct:'',note:''});
const h={};for(let i=60;i>=1;i--)h[dd(i)]=[Math.round((10900-i*13+Math.sin(i/4)*110)*100)/100,Math.round((2300+Math.sin(i/5)*150)*100)/100];
const D0={cats,rate:5,tn:'GST',tx:dt,rec:[{id:'r1',merchant:'Spotify',items:[{name:'Spotify',qty:1,amt:11.99,cat:'Bills > Streaming',taxed:true}],mode:'items',manual:0,rate:5,note:'',pay:'Visa',freq:'monthly',day:24,n:1,on:true,u,next:mo(0,24)<=ymd(T)?mo(-1,24):mo(0,24)},{id:'r2',merchant:'Gym',items:[{name:'Gym membership',qty:1,amt:24.99,cat:'Health',taxed:true}],mode:'items',manual:0,rate:5,note:'',pay:'Debit',freq:'weeks',day:1,n:2,on:true,u,next:dd(-4)}],
alias:{'N:SPK':{name:'Sour Patch Kids',cat:'Groceries'}},del:{},nodup:{},sheet:{},bk:{at:Date.now(),every:7,start:Date.now()},
bud:{all:1200,c:{Groceries:300,Dining:150,Transport:120,Bills:100,Entertainment:80,Clothing:60},u},
acc:{a:[{id:'a1',name:'TD chequing',t:'chq',bal:1840.25,bd:dd(20),bt:u,pay:'Debit',sp:true,u,hist:[[dd(50),1510],[dd(20),1840.25]]},{id:'a2',name:'TD savings',t:'sav',bal:3200,bd:dd(20),bt:u,pay:'',sp:false,u,hist:[[dd(20),3200]]},{id:'a3',name:'CIBC Visa',t:'cc',bal:310.4,bd:dd(20),bt:u,pay:'Visa',sp:true,u,hist:[[dd(20),310.4]]},{id:'a4',name:'2014 Civic',t:'prop',bal:6500,bd:dd(60),bt:u,pay:'',sp:false,u,hist:[[dd(60),6500]]},{id:'a5',name:'Student loan',t:'loan',bal:4100,bd:dd(30),bt:u,pay:'',sp:false,u,hist:[[dd(30),4100]]}],mv:[{id:'m1',u,date:dd(12),from:'a1',to:'a3',amt:250,note:''}],h,main:'a1',mu:u},
inc,inv:{h:H,fx:{USD:1.38},fxu:0,fee:1.5,auto:false}};return D0}
"""
rep("const KP='ledger_plain'","const KP='ledger_plain'") if False else None
rep(",KP='ledger_plain',",",KP='ledger_design_preview',")
rep("D=D||{cats:[...CATS],rate:5,tn:'GST',tx:[],rec:[]};prep();key=true;runRec()}","D=D||DEMO();prep();key=true;runRec()}")
rep("catch(e){toast('Could not save to this browser')}return}","catch(e){}return}")
rep("function toast(t){",DEMO+"\nfunction toast(t){")
# banner noting sample data
rep('<body><div id="sc"><div id="app"></div></div>','<body><div id="sc"><div id="app"></div><div style="max-width:640px;margin:-120px auto 0;padding:0 14px 90px"><small style="color:#6b6b66">Design preview of Ledger · all names and amounts are made up · changes here stay in this preview</small></div></div>')
# no network calls from the preview
s=re.sub(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">','<meta http-equiv="Content-Security-Policy" content="connect-src \'none\'; img-src \'self\' data: blob:; object-src \'none\'; base-uri \'none\'; form-action \'none\'; frame-src \'none\'">',s)
s=s.replace("<title>Ledger</title>","<title>Ledger Design Preview</title>")

# paystub import: the preview can't download the reader, so any picked photo is "read" as made-up paystub text
rep("async function psRead(f,k){",r"""async function psRead(f,k){await new Promise(r=>setTimeout(r,700));const T=new Date(),dd=n=>ymd(new Date(T.getFullYear(),T.getMonth(),T.getDate()-n)),S=[
`NORTHSIDE HARDWARE INC.\nPay Statement   Pay Date: ${dd(1+28*k)}\nEARNINGS      RATE     HOURS    CURRENT     YTD\nRegular       19.50    74.00    1,443.00    30,120.00\nOvertime      29.25     3.00       87.75     1,012.50\nVacation Pay                       61.23     1,220.00\nGROSS PAY                       1,591.98\nDEDUCTIONS             CURRENT\nIncome Tax              175.12\nCPP                      94.72\nEI                       26.11\nNET PAY               1,296.03`,
`NORTHSIDE HARDWARE INC.\nPay Statement   Pay Date: ${dd(15+28*k)}\nEARNINGS      RATE     HOURS    CURRENT     YTD\nRegular       19.50    70.00    1,365.00    28,677.00\nStat Holiday  19.50     8.00      156.00       624.00\nVacation Pay                       60.84     1,158.77\nGROSS PAY                       1,581.84\nDEDUCTIONS             CURRENT\nIncome Tax              174.00\nCPP                      94.12\nEI                       25.94\nParking                  15.00\nNET PAY               1,272.78`];return{text:S[k%2],url:URL.createObjectURL(f)}}
async function psReadReal(f,k){""")
open(out,'w').write(s)
