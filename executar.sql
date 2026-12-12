\set ON_ERROR_STOP on
\encoding UTF8
BEGIN;
CREATE SCHEMA IF NOT EXISTS olist_portfolio;
SET search_path = olist_portfolio;
CREATE TABLE IF NOT EXISTS clientes(id text PRIMARY KEY, pessoa text NOT NULL, cep text, cidade text, uf text);
CREATE TABLE IF NOT EXISTS pedidos(id text PRIMARY KEY, cliente text REFERENCES clientes, status text, compra timestamp, aprovacao timestamp, envio timestamp, entrega timestamp, previsao timestamp);
CREATE TABLE IF NOT EXISTS produtos(id text PRIMARY KEY, categoria text, nome int, descricao int, fotos int, peso int, comprimento int, altura int, largura int);
CREATE TABLE IF NOT EXISTS itens(pedido text REFERENCES pedidos, seq int, produto text REFERENCES produtos, vendedor text, limite timestamp, preco numeric(12,2), frete numeric(12,2), PRIMARY KEY(pedido,seq));
CREATE TABLE IF NOT EXISTS pagamentos(pedido text REFERENCES pedidos, seq int, tipo text, parcelas int, valor numeric(12,2), PRIMARY KEY(pedido,seq));
TRUNCATE itens,pagamentos,pedidos,produtos,clientes;
\copy clientes FROM 'dados/olist_customers_dataset.csv' CSV HEADER
\copy pedidos FROM 'dados/olist_orders_dataset.csv' CSV HEADER
\copy produtos FROM 'dados/olist_products_dataset.csv' CSV HEADER
\copy itens FROM 'dados/olist_order_items_dataset.csv' CSV HEADER
\copy pagamentos FROM 'dados/olist_order_payments_dataset.csv' CSV HEADER
-- Uma linha por pedido entregue. Datas locais, sem conversão de fuso.
CREATE OR REPLACE VIEW vendas AS
WITH i AS (SELECT pedido,sum(preco) gmv,sum(frete) frete FROM itens GROUP BY pedido),
p AS (SELECT pedido,sum(valor) pago FROM pagamentos GROUP BY pedido)
SELECT o.id,c.pessoa,c.uf,o.compra,i.gmv,i.frete,p.pago,
       o.entrega::date-o.previsao::date desvio_dias
FROM pedidos o JOIN clientes c ON c.id=o.cliente
LEFT JOIN i ON i.pedido=o.id LEFT JOIN p ON p.pedido=o.id
WHERE o.status='delivered';

CREATE OR REPLACE VIEW resumo AS
SELECT count(*) pedidos,count(DISTINCT pessoa) clientes,sum(gmv) gmv,
round(avg(gmv),2) ticket,sum(frete) frete,sum(pago) pagamentos,
count(desvio_dias) avaliados,count(*) FILTER(WHERE desvio_dias>0) atrasados,
round(100*avg((desvio_dias>0)::int),2) atraso_pct,
count(*) FILTER(WHERE pago IS NULL) sem_pagamento,
count(*) FILTER(WHERE abs(pago-gmv-frete)>0.01) divergencias
FROM vendas;

CREATE OR REPLACE VIEW mensal AS
WITH serie AS (
 SELECT date_trunc('month',compra)::date mes,count(*) pedidos,sum(gmv) gmv,
 round(avg(gmv),2) ticket,round(100*avg((desvio_dias>0)::int),2) atraso_pct
 FROM vendas GROUP BY 1
), anterior AS (
 SELECT *,lag(gmv) OVER(ORDER BY mes) base,lag(mes) OVER(ORDER BY mes) ultimo FROM serie
)
SELECT mes,pedidos,gmv,ticket,atraso_pct,
CASE WHEN ultimo+interval '1 month'=mes THEN round(100*(gmv/base-1),2) END variacao_pct
FROM anterior ORDER BY mes;

CREATE OR REPLACE VIEW estados AS
SELECT uf,count(*) pedidos,sum(gmv) gmv,count(desvio_dias) avaliados,
count(*) FILTER(WHERE desvio_dias>0) atrasados,
round(100*avg((desvio_dias>0)::int),2) atraso_pct,round(avg(frete),2) frete_medio
FROM vendas GROUP BY uf ORDER BY atrasados DESC,uf;

CREATE OR REPLACE VIEW categorias AS
SELECT dense_rank() OVER(ORDER BY sum(i.preco) DESC) posicao,
coalesce(p.categoria,'sem_categoria') categoria,count(*) itens,sum(i.preco) gmv
FROM itens i JOIN pedidos o ON o.id=i.pedido JOIN produtos p ON p.id=i.produto
WHERE o.status='delivered' GROUP BY 2 ORDER BY 1,2;

CREATE OR REPLACE VIEW recompra AS
WITH frequencia AS (SELECT pessoa,count(*) n FROM vendas GROUP BY pessoa)
SELECT count(*) clientes,count(*) FILTER(WHERE n>1) recorrentes,
round(100*avg((n>1)::int),2) recompra_pct FROM frequencia;

DO $$
BEGIN
 IF (SELECT count(*) FROM pedidos)<>99441 OR
 (SELECT count(*) FROM vendas)<>(SELECT count(*) FROM pedidos WHERE status='delivered') OR
 EXISTS(SELECT 1 FROM vendas WHERE gmv IS NULL) OR
 (SELECT sum(gmv) FROM categorias) IS DISTINCT FROM (SELECT gmv FROM resumo)
 THEN RAISE EXCEPTION 'Confira os arquivos de origem e a granularidade'; END IF;
END $$;
COMMIT;
\copy (SELECT * FROM resumo) TO 'resultados/resumo.csv' CSV HEADER
\copy (SELECT * FROM mensal) TO 'resultados/mensal.csv' CSV HEADER
\copy (SELECT * FROM estados) TO 'resultados/estados.csv' CSV HEADER
\copy (SELECT * FROM categorias) TO 'resultados/categorias.csv' CSV HEADER
\copy (SELECT * FROM recompra) TO 'resultados/recompra.csv' CSV HEADER
TABLE resumo;
TABLE recompra;

BEGIN;
CREATE TABLE IF NOT EXISTS avaliacoes(id text, pedido text, nota int CHECK(nota BETWEEN 1 AND 5), titulo text, comentario text, criada timestamp, respondida timestamp);
TRUNCATE avaliacoes;
\copy avaliacoes FROM 'dados/olist_order_reviews_dataset.csv' CSV HEADER
-- Última resposta por pedido. O texto das avaliações fica fora do relatório.
CREATE OR REPLACE VIEW bi_olist AS
WITH notas AS (
 SELECT DISTINCT ON (pedido) pedido,nota FROM avaliacoes
 ORDER BY pedido,respondida DESC NULLS LAST,criada DESC NULLS LAST,id DESC,nota DESC
)
SELECT to_char(v.compra,'YYYY-MM') mes,to_char(v.compra,'YYYY') ano, uf,
 CASE WHEN desvio_dias IS NULL THEN 'Sem data' WHEN desvio_dias>0 THEN 'Com atraso' ELSE 'No prazo' END prazo,
 count(*) pedidos,sum(gmv) gmv,sum(frete) frete,count(desvio_dias) avaliados,
 count(*) FILTER(WHERE desvio_dias>0) atrasos,count(nota) respostas,coalesce(sum(nota),0) pontos,
 count(*) FILTER(WHERE nota<=2) criticas
FROM vendas v LEFT JOIN notas n ON n.pedido=v.id
GROUP BY 1,2,3,4;
COMMIT;
\copy (SELECT * FROM bi_olist ORDER BY 1,3,4) TO 'resultados/bi_olist.csv' CSV HEADER
SELECT prazo,sum(pedidos),sum(respostas),round(sum(pontos)/sum(respostas),2),round(sum(criticas)*100/sum(respostas),2) FROM bi_olist GROUP BY prazo;
