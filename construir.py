from pathlib import Path
import json,base64,csv,hashlib
def save(path,obj):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def schema(path):
 return {'$schema':'https://developer.microsoft.com/json-schemas/fabric/'+path+'/schema.json'}
def report(path):
 return schema('item/report/definition/'+path)
R='Olist.Report/'
S='Olist.SemanticModel/'
F=R+'definition/'
save('Olist.pbip',dict(schema('pbip/pbipProperties/1.0.0'),version='1.0',artifacts=[{'report':{'path':'Olist.Report'}}],settings={'enableAutoRecovery':True}))
save(R+'definition.pbir',dict(schema('item/report/definitionProperties/2.0.0'),version='4.0',datasetReference={'byPath':{'path':'../Olist.SemanticModel'}}))
save(S+'definition.pbism',dict(schema('item/semanticModel/definitionProperties/1.0.0'),version='1.0',settings={}))
save(F+'version.json',dict(report('versionMetadata/1.0.0'),version='2.0.0'))
save(F+'report.json',dict(report('report/2.0.0'),themeCollection={'baseTheme':dict(name='CY24SU06',reportVersionAtImport='5.55',type='SharedResources'),'customTheme':dict(name='Olist.json',reportVersionAtImport='5.55',type='RegisteredResources')},resourcePackages=[dict(name='RegisteredResources',type='RegisteredResources',items=[dict(name='Olist.json',path='Olist.json',type='CustomTheme')])]))
save(R+'StaticResources/RegisteredResources/Olist.json',dict(name='Olist',dataColors=['#36D9FF','#AF9BFF','#50E5BA','#F8BC75'],background='#101F3C',foreground='#E3EEFF',tableAccent='#36D9FF',textClasses={k:{'color':'#E3EEFF'} for k in ['callout','title','header','label']}))
p=Path('resultados/bi_olist.csv')
raw=p.read_bytes()
cols=raw.decode().splitlines()[0].split(',')
names=['Mês','Ano','UF','Prazo']+cols[4:]
typ=['type text']*4+['Int64.Type','Currency.Type','Currency.Type']+['Int64.Type']*5
types=', '.join('{"'+x+'", '+y+'}' for x,y in zip(cols,typ))
data=base64.b64encode(raw).decode()
m=['let','    Arquivo = Binary.FromText("'+data+'", BinaryEncoding.Base64),','    Fonte = Table.PromoteHeaders(Csv.Document(Arquivo, [Delimiter=",", Encoding=65001]), [PromoteAllScalars=true]),','    Tipos = Table.TransformColumnTypes(Fonte, {'+types+'}, "en-US")','in','    Tipos']
Path('PostgreSQL.pq').write_text('let\n    Fonte = PostgreSQL.Database("localhost", "olist", [Query="SELECT * FROM olist_portfolio.bi_olist"]),\n'+'\n'.join(m[3:]),encoding='utf8')
money='"R$" #,0.00';pct='0.00%';n='#,0'
measures={'Pedidos entregues':('SUM(Olist[pedidos])',n),'Valor vendido':('SUM(Olist[gmv])',money),'Ticket médio':('DIVIDE([Valor vendido], [Pedidos entregues])',money),'Frete médio':('DIVIDE(SUM(Olist[frete]), [Pedidos entregues])',money),'Taxa de atraso':('DIVIDE(SUM(Olist[atrasos]), SUM(Olist[avaliados]))',pct),'Entregas atrasadas':('SUM(Olist[atrasos])',n),'Avaliações':('SUM(Olist[respostas])',n),'Nota média':('DIVIDE(SUM(Olist[pontos]), [Avaliações])','0.00'),'Notas 1 ou 2':('DIVIDE(SUM(Olist[criticas]), [Avaliações])',pct),'Cobertura':('DIVIDE([Avaliações], [Pedidos entregues])',pct)}
table=dict(name='Olist',columns=[dict(name=y,dataType={'type text':'string','Int64.Type':'int64','Currency.Type':'decimal'}[t],sourceColumn=x,isHidden=i>=4,summarizeBy='none') for i,(x,y,t) in enumerate(zip(cols,names,typ))],partitions=[dict(name='Olist',mode='import',source=dict(type='m',expression=m))],measures=[dict(name=k,expression=a,formatString=b) for k,(a,b) in measures.items()])
exec(Path("medidas.py").read_text(encoding="utf8"))
save(S+'model.bim',dict(name='Olist',compatibilityLevel=1600,model=dict(culture='pt-BR',sourceQueryCulture='pt-BR',defaultPowerBIDataSourceVersion='powerBI_V3',tables=[table])))
def lit(v):return {'expr':{'Literal':{'Value':v}}}
def color(c):return {'solid':{'color':lit("'"+c+"'")}}
def obj(**kw):return [dict(properties=kw)]
def field(k):
 return {('Measure' if k in measures else 'Column'):dict(Expression={'SourceRef':{'Entity':'Olist'}},Property=k)}
def vis(kind,title,x,y,w,h,roles,sort=None):
 global idx
 idx+=1
 name=hashlib.sha1((pid+str(idx)).encode()).hexdigest()[:20]
 state={role:dict(projections=[dict(field=field(k),queryRef='Olist.'+k,nativeQueryRef=k) for k in keys]) for role,keys in roles.items()}
 q=dict(queryState=state)
 if sort:q['sortDefinition']=dict(sort=[dict(field=field(sort),direction='Ascending' if sort=='Mês' else 'Descending')])
 vo=dict(title=obj(show=lit('true'),text=lit("'"+title+"'"),fontColor=color('#D5E7FF'),fontSize=lit('12D')),background=obj(show=lit('true'),color=color('#101F3C'),transparency=lit('0D')))
 visual=dict(visualType=kind,query=q,visualContainerObjects=vo)
 if kind=='card':visual['objects']=dict(labels=obj(color=color('#40DBFC'),fontSize=lit('23D')),categoryLabels=obj(show=lit('false')))
 if kind=='slicer':visual['objects']=dict(data=obj(mode=lit("'Dropdown'")),header=obj(show=lit('false')))
 if kind in ['lineChart','clusteredBarChart']:
  visual['objects']={k:obj(labelColor=color('#D0DCF6'),fontSize=lit('10D'),showAxisTitle=lit('false')) for k in ['categoryAxis','valueAxis']}
  if kind=='clusteredBarChart':visual['objects']['labels']=obj(show=lit('true'),color=color('#F0F7FF'),labelDisplayUnits=lit('1D'))
 if kind=='slicer':visual['objects']['items']=obj(fontColor=color('#EAF5FF'))
 if kind=='tableEx':
  visual['objects']=dict(grid=obj(rowPadding=lit('4D')),values=obj(fontColorPrimary=color('#F0F5FF'),fontColorSecondary=color('#DCEAFF')))
  if title.startswith('Brasil'):visual['objects']['grid']=obj(imageHeight=lit('300D'))
 if kind=='pageNavigator':
  visual.pop('query')
  visual['objects']=dict(text=obj(fontColor=color('#EAF5FF'),fontSize=lit('11D')),fill=obj(show=lit('true'),fillColor=color('#16325A')))
 if kind=='card' and h<80:
  vo['title']=obj(show=lit('false'))
  visual['objects']['labels']=obj(color=color('#70E6D7'),fontSize=lit('13D'))
 if kind=='card' and title in ['Avaliações','Pedidos entregues']:
  visual['objects']['labels'][0]['properties']['labelDisplayUnits']=lit('1D')
 if kind=='textbox':
  visual=dict(visualType=kind,visualContainerObjects=dict(background=vo['background']),objects={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':title,'textStyle':{'fontSize':'17pt','fontWeight':'bold','color':'#44DCFF'}}]}]}}]})
 save(folder+'visuals/'+name+'/visual.json',dict(report('visualContainer/2.1.0'),name=name,position=dict(x=x,y=y,width=w,height=h,z=idx*1000,tabOrder=idx),visual=visual))
pages=['01  Vendas','02  Clientes','03  Estratégia']
ids=[hashlib.md5(x.encode()).hexdigest()[:20] for x in pages]
save(F+'pages/pages.json',dict(report('pagesMetadata/1.0.0'),pageOrder=ids,activePageName=ids[0]))
for i,pid in enumerate(ids):
 idx=0;folder=F+'pages/'+pid+'/'
 save(folder+'page.json',dict(report('page/2.0.0'),name=pid,displayName=pages[i],displayOption='FitToPage',width=1280,height=840,objects=dict(background=obj(color=color('#050C20'),transparency=lit('0D')))))
 vis('textbox','OLIST    /    '+['Vendas e logística','Experiência do cliente','Prioridades regionais'][i]+'     •     Paulo Carvalho',16,11,715,48,{})
 vis('pageNavigator','',740,10,520,45,{})
 for j,k in enumerate(['Ano','UF','Prazo'][:2 if i==2 else 3]):
  vis('slicer',['Ano de compra','Estado de destino','Situação da entrega'][j],20+j*417,65,406,76,dict(Values=[k]))
 def note(k,x,y,w):vis('card',k,x,y,w,45,dict(Values=[k]))
 if i==2:
  note('Foco regional',854,79,406)
  vis('tableEx','Brasil  /  Taxa de atraso por UF',20,154,437,388,dict(Values=['Brasil']))
  vis('textbox','🟢 < 5%   🟠 5 a < 10%   🔴 ≥ 10%',20,548,437,52,{})
  vis('clusteredBarChart','Nota média por situação da entrega',469,154,791,235,dict(Category=['Prazo'],Y=['Nota média']),'Nota média')
  note('Diferença de nota',469,401,791)
  vis('tableEx','Prioridades por volume de atrasos',469,458,791,360,dict(Values=['UF','Entregas atrasadas','Taxa de atraso','Sinal de prazo','Nota média','Sinal de nota']),'Entregas atrasadas')
  vis('card','Nota no prazo',20,605,212,101,dict(Values=['Nota Dentro']))
  vis('card','Nota com atraso',244,605,213,101,dict(Values=['Nota Fora']))
  vis('card','Entregas atrasadas',20,717,437,101,dict(Values=['Entregas atrasadas']))
  continue
 cards=['Avaliações','Nota média','Notas 1 ou 2','Cobertura'] if i else ['Valor vendido','Pedidos entregues','Ticket médio','Taxa de atraso']
 for j,k in enumerate(cards):vis('card',k,20+j*313,154,300,94,dict(Values=[k]))
 for j,k in enumerate(['Movimento Satisfação','Leitura das notas'] if i else ['Movimento Venda','Movimento Volume']):note(k,20+625*j,260,612)
 a,b=('Nota média','Notas 1 ou 2') if i else ('Valor vendido','Entregas atrasadas')
 vis('lineChart',a+' por mês de compra',20,317,763,255,dict(Category=['Mês'],Y=[a]),'Mês')
 k='Prazo' if i else 'UF'
 vis('clusteredBarChart',b+(' por prazo' if i else ' por UF'),795,317,465,255,dict(Category=[k],Y=[b]),b)
 vis('tableEx','Desempenho por estado',20,584,832,235,dict(Values=['UF']+cards+(['Pedidos entregues','Sinal de nota'] if i else ['Frete médio','Sinal de prazo'])),cards[0])
 vis('card','Nota no prazo' if i else 'Frete médio',864,584,396,107,dict(Values=['Nota Dentro' if i else 'Frete médio']))
 vis('card','Nota com atraso' if i else 'Entregas atrasadas',864,703,396,116,dict(Values=['Nota Fora' if i else 'Entregas atrasadas']))
