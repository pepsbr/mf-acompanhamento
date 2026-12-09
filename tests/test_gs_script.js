const fs=require("fs");
let src=fs.readFileSync(require("path").join(__dirname,"..","apps-script","planilha-google.gs"),"utf8").replace("__TOKEN__","tok");
// planilha falsa: 5 colunas de dados, 12-13 de id; colunas 6-10 com "fórmulas" que não podem ser tocadas
class Sheet{constructor(){this.g=[];this.maxR=40;this.fmt={}}
 get(r,c){return (this.g[r-1]||[])[c-1]}
 set(r,c,v){(this.g[r-1]=this.g[r-1]||[])[c-1]=v}
 getLastRow(){let l=0;this.g.forEach((row,i)=>{if(row&&row.some(x=>x!==undefined&&x!==""))l=i+1});return l}
 getMaxRows(){return this.maxR} insertRowsAfter(a,n){this.maxR+=n} setFrozenRows(){}
 getRange(r,c,nr=1,nc=1){const s=this;return{getValues(){const o=[];for(let i=0;i<nr;i++){const row=[];for(let j=0;j<nc;j++){const v=s.get(r+i,c+j);row.push(v===undefined?"":v)}o.push(row)}return o},
  setValues(v){if(r+nr-1>s.maxR)throw new Error("fora");for(let i=0;i<nr;i++)for(let j=0;j<nc;j++)s.set(r+i,c+j,v[i][j])},getValue(){const v=s.get(r,c);return v===undefined?"":v},setNumberFormat(){}}}
 clearContents(){this.g=[]}}
const sheets={};const ss={getSheetByName:n=>sheets[n]||null,insertSheet:n=>sheets[n]=new Sheet()};
global.SpreadsheetApp={getActive:()=>ss};global.LockService={getScriptLock:()=>({waitLock(){},releaseLock(){}})};
global.ContentService={MimeType:{JSON:1},createTextOutput:s=>({s,setMimeType(){return this}})};
eval(src+";global.doPost=doPost");
const post=o=>JSON.parse(doPost({postData:{contents:JSON.stringify(o)}}).s);
const tx=(id,u,extra={})=>Object.assign({id,u,d:0,date:"2026-11-05",desc:"d"+id,cat:"Mercado",pag:"Pix",valor:10},extra);
let ok=true;const eq=(a,b,m)=>{const A=JSON.stringify(a),B=JSON.stringify(b);if(A!==B){ok=false;console.log("FALHOU",m,A,B)}else console.log("ok",m)};
console.log(post({token:"x",txs:[]}));
// aba existente do usuário: cabeçalho, uma linha manual, e "fórmulas" nas colunas 6-10 até a linha 30
const sh=sheets["Lançamentos"]=new Sheet();["Data","Descrição","Categoria","Forma","Valor"].forEach((v,i)=>sh.set(1,i+1,v));
sh.set(2,1,new Date(0));sh.set(2,2,"manual");sh.set(2,5,99);
for(let r=2;r<=30;r++)for(let c=6;c<=10;c++)sh.set(r,c,"=F");
let r=post({token:"tok",txs:[tx("a",1),tx("b",1)],cats:[{name:"Mercado",mov:"Saída",grupo:"Essencial",nat:"Variável",orc:0}]});
eq([r.ok,r.novos],[true,2],"novos");
eq([sh.get(2,2),sh.get(3,2),sh.get(4,2)],["manual","da","db"],"linha manual preservada e novos depois");
eq([sh.get(3,6),sh.get(30,10)],["=F","=F"],"fórmulas intactas");
r=post({token:"tok",txs:[tx("a",1),tx("b",1)]});eq([r.novos,r.atualizados],[0,0],"reenvio idempotente");
r=post({token:"tok",txs:[tx("a",2,{valor:55,desc:"novo"})]});eq([sh.get(3,2),sh.get(3,5),r.atualizados],["novo",55,1],"edição");
r=post({token:"tok",txs:[tx("a",1,{valor:1})]});eq(sh.get(3,5),55,"versão antiga não sobrescreve");
r=post({token:"tok",txs:[tx("b",3,{d:1})]});eq([sh.get(4,2),r.removidos],["",1],"exclusão limpa a linha");
r=post({token:"tok",txs:[tx("b",1)]});eq(sh.get(4,2),"","aparelho atrasado não ressuscita");
r=post({token:"tok",txs:[tx("c",4)]});eq([sh.get(5,2)],["dc"],"novo ocupa próxima linha livre");
const many=[];for(let i=0;i<60;i++)many.push(tx("m"+i,5));r=post({token:"tok",txs:many});eq([r.ok,r.novos,sh.getMaxRows()>=62],[true,60,true],"cresce além das linhas pré-formatadas");
eq(sheets["App Categorias"].get(2,1),"Mercado","categorias");
console.log(ok?"TUDO OK":"HÁ FALHAS");
