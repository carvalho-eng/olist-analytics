def add(k,expr,image=False):
 measures[k]=(expr,'')
 item=dict(name=k,expression=expr)
 if image:item['dataCategory']='ImageUrl'
 table['measures'].append(item)
for key,metric in [('Venda','Valor vendido'),('Volume','Pedidos entregues'),('Satisfação','Nota média'),('Atraso','Taxa de atraso')]:
 diff='DIVIDE(vAtual-vBase,vBase)' if key in ['Venda','Volume'] else '(vAtual-vBase)'+('*100' if key=='Atraso' else '')
 mask='0.0%' if key in ['Venda','Volume'] else '0.00'
 unit={'Satisfação':' pts','Atraso':' p.p.'}.get(key,'')
 add('Movimento '+key,f'''VAR vMes = MAX(Olist[Mês])
VAR vData = DATE(VALUE(LEFT(vMes,4)),VALUE(RIGHT(vMes,2)),1)
VAR vPrev = FORMAT(EDATE(vData,-1),"yyyy-MM")
VAR vAtual = CALCULATE([{metric}],Olist[Mês]=vMes)
VAR vBase = CALCULATE([{metric}],REMOVEFILTERS(Olist[Ano]),Olist[Mês]=vPrev)
VAR vDif = {diff}
RETURN "{metric}   ·   " & IF(ISBLANK(vMes) || ISBLANK(vAtual) || ISBLANK(vBase) || ISBLANK(vDif),"Sem comparação",IF(vDif>0,"▲ ",IF(vDif<0,"▼ ","= ")) & FORMAT(ABS(vDif),"{mask}") & "{unit}   ·   " & FORMAT(vData,"MM/yy") & " vs " & FORMAT(EDATE(vData,-1),"MM/yy"))''')
add('Sinal de prazo','IF(ISBLANK([Taxa de atraso]), "—", SWITCH(TRUE(), [Taxa de atraso] >= 0.10, "🔴 Alto", [Taxa de atraso] >= 0.05, "🟠 Médio", "🟢 Baixo"))')
add('Sinal de nota','IF(ISBLANK([Nota média]), "—", SWITCH(TRUE(), [Nota média] < 3, "🔴 Baixa", [Nota média] < 4, "🟠 Regular", "🟢 Boa"))')
add('Foco regional','''VAR vTop = TOPN(1,VALUES(Olist[UF]),[Entregas atrasadas],DESC,Olist[UF],ASC)
RETURN IF([Entregas atrasadas]>0, CONCATENATEX(vTop,Olist[UF] & " lidera com " & FORMAT([Entregas atrasadas],"#,0") & " atrasos."),"Sem atrasos registrados.")''')
add('Leitura das notas','''IF([Avaliações]>0,FORMAT([Notas 1 ou 2],"0.0%") & " das avaliações são de 1 ou 2 estrelas.","Sem avaliações.")''')
for nome,prazo in [('Dentro','No prazo'),('Fora','Com atraso')]:
 add('Nota '+nome,'CALCULATE([Nota média],Olist[Prazo]="'+prazo+'")')
add('Diferença de nota','''VAR vDif = [Nota Dentro]-[Nota Fora]
RETURN IF(ISBLANK([Nota Dentro]) || ISBLANK([Nota Fora]),"Sem base para comparar", "Nota no prazo menos nota com atraso = " & FORMAT(vDif,"+0.00;-0.00;0.00") & " pts")''')
parts=["<svg xmlns='http://www.w3.org/2000/svg' width='360' height='320' viewBox='0 0 410 405'>"]
labels=[]
for uf,(path,x,y) in json.load(open('brasil.json')).items():
 parts.append(f"<path stroke='%23050C20' stroke-width='1' d='{path}' fill='")
 parts.append('VAR vTaxa = CALCULATE([Taxa de atraso], KEEPFILTERS(Olist[UF]="'+uf+'")) RETURN SWITCH(TRUE(),ISBLANK(vTaxa),"%23344762",vTaxa>=0.10,"%23FF917F",vTaxa>=0.05,"%23F7C35D","%2340DCCD")')
 parts.append("'/>")
 if uf not in ['DF','AL','SE','ES','RN','RJ','PB']:labels.append(f"<text x='{x}' y='{y+3}'>{uf}</text>")
parts+=["<g fill='%23050C20' text-anchor='middle' font-size='9' font-family='Arial'>"+''.join(labels)+"</g></svg>"]
add('Brasil','"data:image/svg+xml;utf8," & '+' & '.join('('+s+')' if s.startswith('VAR') else '"'+s+'"' for s in parts),True)
