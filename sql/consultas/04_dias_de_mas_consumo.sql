-- Los 10 días de mayor consumo y qué temperatura hacía
SELECT fecha, round(d.demanda_mwh) AS demanda_mwh, t.temperatura_c
FROM demanda d
LEFT JOIN temperatura t USING (fecha)
ORDER BY d.demanda_mwh DESC, fecha
LIMIT 10;
