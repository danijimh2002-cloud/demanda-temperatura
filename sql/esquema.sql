-- Un registro por día del periodo, aunque le falte algún dato
CREATE TABLE IF NOT EXISTS dias (
    fecha date PRIMARY KEY,
    es_fin_de_semana boolean GENERATED ALWAYS AS (EXTRACT(ISODOW FROM fecha) >= 6) STORED
);

CREATE TABLE IF NOT EXISTS demanda (
    fecha date PRIMARY KEY REFERENCES dias,
    demanda_mwh numeric NOT NULL
);

CREATE TABLE IF NOT EXISTS temperatura (
    fecha date PRIMARY KEY REFERENCES dias,
    temperatura_c numeric NOT NULL
);
