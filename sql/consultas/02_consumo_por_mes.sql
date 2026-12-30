-- Consumo y temperatura media de cada mes
SELECT to_char(fecha, 'YYYY-MM') AS mes,
       count(d.demanda_mwh) AS dias,
       round(avg(d.demanda_mwh)) AS media_mwh,
       round(avg(t.temperatura_c), 1) AS temperatura_media
FROM dias
JOIN demanda d USING (fecha)
LEFT JOIN temperatura t USING (fecha)
GROUP BY mes
ORDER BY mes;
