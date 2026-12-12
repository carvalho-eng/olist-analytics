let
    Fonte = PostgreSQL.Database("localhost", "olist", [Query="SELECT * FROM olist_portfolio.bi_olist"]),
    Tipos = Table.TransformColumnTypes(Fonte, {{"mes", type text}, {"ano", type text}, {"uf", type text}, {"prazo", type text}, {"pedidos", Int64.Type}, {"gmv", Currency.Type}, {"frete", Currency.Type}, {"avaliados", Int64.Type}, {"atrasos", Int64.Type}, {"respostas", Int64.Type}, {"pontos", Int64.Type}, {"criticas", Int64.Type}}, "en-US")
in
    Tipos