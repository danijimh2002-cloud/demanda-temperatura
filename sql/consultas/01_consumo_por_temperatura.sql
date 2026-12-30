-- ¿Cuánto sube el consumo con frío o con calor? Solo laborables, para no mezclar el efecto del fin de semana
WITH tramos AS (
    SELECT CASE WHEN t.temperatura_c < 10 THEN 1
                WHEN t.temperatura_c < 15 THEN 2
                WHEN t.temperatura_c < 20 THEN 3
                WHEN t.temperatura_c < 25 THEN 4
                ELSE 5 END AS orden,
           d.demanda_mwh
    FROM dias
    JOIN demanda d USING (fecha)
    JOIN temperatura t USING (fecha)
    WHERE NOT dias.es_fin_de_semana
), medias AS (
    SELECT orden, count(*) AS dias, avg(demanda_mwh) AS media
    FROM tramos
    GROUP BY orden
)
SELECT (ARRAY['menos de 10', '10 a 15', '15 a 20', '20 a 25', '25 o más'])[orden] AS tramo,
       dias,
       round(media) AS media_mwh,
       round(100 * (media / min(media) OVER () - 1), 1) AS pct_sobre_minimo
FROM medias
ORDER BY orden;
