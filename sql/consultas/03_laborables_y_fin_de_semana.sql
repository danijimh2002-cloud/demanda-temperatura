-- ¿Cuánto baja el consumo en fin de semana? (los festivos cuentan como laborables)
SELECT CASE WHEN es_fin_de_semana THEN 'fin de semana' ELSE 'laborable' END AS tipo,
       count(*) AS dias,
       round(avg(demanda_mwh)) AS media_mwh
FROM dias
JOIN demanda USING (fecha)
GROUP BY es_fin_de_semana
ORDER BY es_fin_de_semana;
