-- Cada mes frente al mismo mes del año anterior (medias diarias, por si un mes está incompleto)
WITH meses AS (
    SELECT date_trunc('month', fecha)::date AS inicio, avg(demanda_mwh) AS media
    FROM demanda
    GROUP BY inicio
)
SELECT to_char(m.inicio, 'YYYY-MM') AS mes,
       round(m.media) AS media_mwh,
       round(100 * (m.media / a.media - 1), 1) AS pct_cambio
FROM meses m
LEFT JOIN meses a ON a.inicio = (m.inicio - interval '1 year')::date
ORDER BY m.inicio;
