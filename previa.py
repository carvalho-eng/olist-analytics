from pathlib import Path
import csv,json
rows=list(csv.reader(Path('resultados/bi_olist.csv').open(encoding='utf8')))[1:]
assert len(rows)==936 and sum(int(r[4]) for r in rows)==96478
assert round(sum(float(r[5]) for r in rows),2)==13221498.11
Path('Previa.html').write_text('''<!doctype html><html lang=pt-BR><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Olist | Paulo Carvalho</title>
<style>
body{background:#050c20;color:#eef5ff;font:15px system-ui;margin:auto;padding:3vw;max-width:1100px}header,nav,article{display:flex;justify-content:space-between;gap:10px;align-items:center;flex-wrap:wrap}header{color:#54daf5;letter-spacing:2px;font-size:12px}h1{font-size:clamp(25px,4vw,42px);margin:25px 0 10px}button,select,section{color:inherit;background:#101f3c;border:0;border-radius:12px;padding:14px}button,select{cursor:pointer;font-weight:bold}button.on{background:#42daf7;color:#041128}main,aside{display:grid;gap:12px;grid-template-columns:repeat(4,1fr);margin-top:18px}section{padding:19px;min-width:0}aside{grid-template-columns:1.4fr 1fr}b{display:block;font-size:clamp(18px,2vw,28px);margin-top:9px;color:#50e0ff}p,small{color:#b3c5df;line-height:1.6}i{display:block;background:#ac99ff;height:6px;border-radius:5px;margin:6px 0 12px}#bars{display:flex;height:180px;gap:1%;align-items:end}#bars button{background:#38cdea;flex:1;padding:0;border-radius:4px 4px 0 0;min-height:2px}#bars button:hover,#bars button:focus{background:#aa98ff}table{width:100%;text-align:right;border-collapse:collapse}td,th{padding:10px;border-bottom:1px solid #243650}td:first-child,th:first-child{text-align:left}h3{margin:0 0 20px} @media(max-width:740px){main{grid-template-columns:1fr 1fr}aside{grid-template-columns:1fr}section{padding:12px}}
path{cursor:pointer}path:hover,path:focus{stroke:white;stroke-width:3}</style><header><strong>OLIST　 /　 PAULO CARVALHO</strong> PRÉVIA WEB　·　2016 – 2018</header>
<h1>Vendas e experiência do cliente</h1><p>Pedidos entregues por data de compra. Os filtros afetam toda a prévia.</p>
<nav><div><button id="a">Vendas</button> <button id="b">Avaliações</button> <button id="c">Estratégia</button></div><div id="filters"></div></nav>
<div id="out"></div>
<script>
const rows=DATA,$=s=>document.getElementById(s),n=(x,t=0)=>x.toLocaleString('pt-BR',{minimumFractionDigits:t,maximumFractionDigits:t}),fmt=(v,t)=>v==null?'—':t==='R'?'R$ '+n(v,2):t==='%'?n(v*100,2)+'%':n(v,t),div=(a,b)=>b?a/b:null;
let page=0;SCRIPT
for(let i=1;i<=3;i++){let s=document.createElement('select');s.id='f'+i;s.setAttribute('aria-label',['','Ano','UF','Prazo'][i]);s.add(new Option(['','Todos os anos','Brasil','Todos os prazos'][i],''));for(let x of [...new Set(rows.map(r=>r[i]))].sort())s.add(new Option(x,x));s.onchange=draw;$('filters').append(s)}
function metrics(rs){let sum=i=>rs.reduce((s,r)=>s+Number(r[i]),0),p=sum(4),v=sum(5),q=sum(9);return page===1?[q,div(sum(10),q),div(sum(11),q),div(q,p)]:[v,p,div(v,p),div(sum(8),sum(7))]}
function group(rs,j){return [...new Set(rs.map(r=>r[j]))].sort().map(k=>[k,metrics(rs.filter(r=>r[j]===k))])}
function draw(){
$('c').className=page===2?'on':'';$('f3').hidden=page===2;

$('a').className=page?'':'on';$('b').className=page===1?'on':'';
let rs=rows.filter(r=>[1,2,3].every(i=>!$('f'+i).value||r[i]===$('f'+i).value));
if(page===2){rs=rows.filter(r=>[1,2].every(i=>!$('f'+i).value||r[i]===$('f'+i).value));if(rs.length)return strategic(rs)}
if(!rs.length){$('out').innerHTML='<p>Sem pedidos nesse recorte. Altere os filtros.</p>';return}
let titles=page?['Avaliações','Nota média','Notas 1 ou 2','Cobertura']:['Valor vendido','Pedidos','Ticket médio','Atraso'],types=page?[0,2,'%','%']:['R',0,'R','%'],m=metrics(rs),j=page?1:0,trend=group(rs,0),max=Math.max(...trend.map(x=>x[1][j])),rank=group(rs,page?3:2).map(([k,v])=>[k,page?v[2]:rs.filter(r=>r[2]===k).reduce((s,r)=>s+Number(r[8]),0)]).sort((a,b)=>b[1]-a[1]).slice(0,5);
$('out').innerHTML='<main>'+m.map((v,i)=>'<section><small>'+titles[i]+'</small><b>'+fmt(v,types[i])+'</b></section>').join('')+'</main><aside><section><h3>'+titles[j]+' por mês</h3><p id="tip"></p><div id="bars"></div><article><small>'+trend[0][0]+'</small><small>'+trend.at(-1)[0]+'</small></article></section><section><h3>'+(page?'Notas 1 ou 2 por prazo':'Mais atrasos por estado')+'</h3>'+rank.map(([k,v])=>'<article>'+k+'<strong>'+fmt(v,page?'%':0)+'</strong></article><i style="width:'+100*v/(rank[0][1]||1)+'%"></i>').join('')+'</section></aside><p>Somente meses com pedidos. A amostra de 2016 é parcial. Notas de 1 a 5, considerando a última avaliação por pedido.</p><section style="overflow:auto"><table><thead><tr><th>UF</th>'+titles.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+group(rs,2).sort((a,b)=>b[1][0]-a[1][0]).map(([k,v])=>'<tr><td>'+k+'</td>'+v.map((x,i)=>'<td>'+fmt(x,types[i])+'</td>').join('')+'</tr>').join('')+'</tbody></table></section>';
let last=trend.at(-1)[0],dt=new Date(last+'-01T00:00:00Z');dt.setUTCMonth(dt.getUTCMonth()-1);let prev=dt.toISOString().slice(0,7),base=metrics(rows.filter(r=>r[0]===prev&&[2,3].every(i=>!$('f'+i).value||r[i]===$('f'+i).value)))[j],cur=trend.at(-1)[1][j];
if(base&&cur!=null){let diff=page?cur-base:100*(cur/base-1);document.querySelector('main').insertAdjacentHTML('afterend','<p style="color:#70e6d7">'+titles[j]+' • '+last+' vs '+prev+'　'+(diff>0?'▲ ':diff<0?'▼ ':'')+n(Math.abs(diff),2)+(page?' pontos':'%')+'</p>')}
for(let [k,v] of trend){let t=document.createElement('button');t.title=k+'  •  '+fmt(v[j],types[j]);t.style.height=100*v[j]/(max||1)+'%';t.onfocus=t.onclick=t.onmouseenter=()=>$('tip').textContent=t.title;$('bars').append(t);if(v[j]===max||!$('tip').textContent)t.onclick()}}
$('a').onclick=()=>{page=0;draw()};$('b').onclick=()=>{page=1;draw()};draw()
</script></html>'''.replace('SCRIPT',Path('estrategia.js').read_text(encoding='utf8').replace('=GEO','= '+Path('brasil.json').read_text())).replace('=DATA,','='+json.dumps(rows)+','),encoding='utf8')
