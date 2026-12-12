# Olist | Vendas e experiência do cliente
Paulo Carvalho • PostgreSQL 16 + Power BI • Brasil, setembro de 2016 a agosto de 2018

## Onde priorizar a redução de atrasos?

São Paulo concentrou 1.820 entregas atrasadas, com taxa de 4,49%. No Rio de Janeiro foram 1.495 atrasos e taxa de 12,11%. Para reduzir o número absoluto de atrasos, investigaria primeiro as rotas paulistas. Para entender a frequência do problema, começaria pelo Rio e compararia rotas com distâncias e prazos semelhantes.

| Indicador | Resultado |
|---|---:|
| Pedidos entregues | 96.478 |
| Valor dos produtos sem frete | R$ 13.221.498,11 |
| Ticket médio | R$ 137,04 |
| Entregas atrasadas | 6.534 de 96.470 com datas válidas |
| Pedidos avaliados | 95.832 |

## Relatório no Power BI Desktop

![Vendas e logística](vendas.webp)

<details>
<summary>Experiência do cliente e prioridades regionais</summary>

![Avaliações dos clientes](clientes.webp)

![Mapa e prioridades regionais](estrategia.webp)

</details>

[Consultar o SQL](executar.sql) · [Ver a consulta Power Query](PostgreSQL.pq) · [Explorar a base agregada](bi_olist.csv)


## Abrir no Windows

[Baixar o código e os dados agregados](https://github.com/carvalho-eng/olist-analytics/archive/refs/heads/main.zip) · [Baixar a prévia para navegador](./Previa.html?raw=true)

1. Extraia o ZIP e abra a pasta que contém `montar.py`. Com Python 3 instalado, execute `python montar.py` nessa pasta. O script usa somente a biblioteca padrão e gera Olist.pbip, Olist.Report e Olist.SemanticModel. Mantenha os três juntos.
2. Abra Olist.pbip no Power BI Desktop atualizado. Se o formato não estiver habilitado, confira as opções de recursos de visualização para projetos PBIP e relatório PBIR e reinicie o aplicativo.
3. Clique em **Página Inicial → Atualizar** para carregar os dados incorporados. O projeto não inclui cache do Desktop. Salve como PBIX se quiser uma cópia única.
4. Verifique 96.478 pedidos e R$ 13.221.498,11 em produtos antes de filtrar. Os filtros são locais de cada página. Em Experiência do cliente, alterne entre Com atraso e No prazo.

A prévia Previa.html funciona offline em navegador moderno e usa os mesmos dados agregados. A prévia mantém os filtros entre telas e ignora o filtro de prazo em Estratégia para permitir a comparação. Foi desenvolvida separadamente e não reproduz a renderização do Desktop.

## Versão 3.1

Use Ctrl + clique nos botões de navegação em modo de edição ou as abas inferiores. O mapa da página Estratégia é uma imagem SVG calculada por DAX. Escolha a UF pelo filtro no Power BI. Na prévia HTML também é possível clicar no mapa. A tabela permite conferir os valores se o Desktop limitar o tamanho da imagem.

![Estratégia na prévia web](Estrategia.png)

Os cartões de movimento comparam o último mês disponível no recorte ao mês civil anterior, inclusive na virada do ano. As setas indicam direção. A mudança da nota é em pontos. Na base completa, agosto de 2018 teve queda de 3,38% nas vendas em relação a julho. Confira também PE (9,60% de atraso) e Brasil (4,29 no prazo e 2,27 com atraso). Os dois cartões de comparação de notas ignoram o filtro de prazo.

A sinalização condicional é feita por medidas com ícones e texto. Os limites são escolhas analíticas. Atraso abaixo de 5% é baixo, a partir de 10% é alto. Nota abaixo de 3 é baixa, a partir de 4 é boa. O mapa usa a [malha simplificada do IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&formato=application/vnd.geo+json&qualidade=minima), com simplificação adicional para o relatório. Cinza indica ausência de dados.

## Resultado e decisão

Entre pedidos avaliados, 62,42% das 6.381 respostas de entregas atrasadas tiveram nota 1 ou 2. Nas entregas no prazo, foram 9,27% de 89.443 respostas. Investigue rotas com maior volume de atrasos e compare categorias e períodos antes de atribuir a diferença ao prazo. Essa associação não estabelece causalidade.

## Modelo

A tabela Olist tem 936 linhas agrupadas por mês da compra, ano, estado do cliente e prazo. A última resposta por pedido evita duplicidade. As medidas DAX usam somas e razões dos totais filtrados. Ticket e valor vendido excluem frete. Cobertura divide respostas por pedidos. Oito pedidos sem datas suficientes não entram na taxa de atraso. Meses ausentes não representam vendas zero. 2016 tem cobertura parcial.

## Usar o PostgreSQL em lugar da cópia incorporada

1. Extraia os CSVs do [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) em dados. Atribuição à Olist. Dados derivados sob [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). O pacote exclui os CSVs brutos.
2. Use um banco de estudos chamado olist. Na raiz execute `psql -X -U postgres -d olist -f executar.sql`. O script substitui os registros de seis tabelas em olist_portfolio. A view bi_olist exporta resultados/bi_olist.csv. A conexão do relatório não lê comentários nem identificadores de clientes.
3. Em Transformar dados, selecione Olist e substitua o conteúdo do Editor Avançado pelo texto de PostgreSQL.pq. Ajuste localhost e o banco, autentique no Desktop, feche e aplique. A conexão usa importação. Atualize após mudanças na origem.
4. Como alternativa, com o Desktop fechado, rode `python construir.py` e `python previa.py` na raiz para regerar a partir do CSV. Faça isso em uma cópia pois substitui as definições, inclusive ajustes manuais e a conexão. Previa.png é uma captura estática.

## Validação

SQL executado no PostgreSQL 16.2. Estrutura PBIP, PBIR e PBISM conferida com esquemas JSON da Microsoft. Totais e filtros da prévia testados em navegador. As capturas da versão 3.1 mostram as três páginas carregadas no Desktop com os dados incorporados. A conexão opcional ao PostgreSQL pelo Desktop não foi testada.
