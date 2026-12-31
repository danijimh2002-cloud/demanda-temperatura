# Demanda eléctrica y temperatura en España

¿Cuánto sube el consumo eléctrico cuando hace mucho frío o mucho calor?

Un pipeline que descarga la demanda diaria y la temperatura, las valida, las carga en PostgreSQL
y responde la pregunta con SQL.

## Respuesta corta

Entre el 01-01-2024 y el 29-12-2026, en días de lunes a viernes, frente a los días suaves (15 a 20 °C):

| Temperatura media del día | Días | Demanda media diaria (GWh) | Consumo de más |
|---|---|---|---|
| Menos de 10 °C | 87 | 770 | **+14,4 %** |
| 10 a 15 °C | 240 | 727 | +8,0 % |
| 15 a 20 °C | 171 | 673 | referencia |
| 20 a 25 °C | 139 | 714 | +6,1 % |
| 25 °C o más | 145 | 793 | **+17,9 %** |

- El consumo sube tanto con el frío como con el calor, y en estos datos **el calor pesa más**.
- En fin de semana se consume un **13 % menos** que de lunes a viernes (634 frente a 730 GWh).
- De los 10 días de mayor consumo, 9 son de julio y 1 de enero.

Es una relación observada, no una prueba de causa: no se separan los festivos, la actividad económica
ni las horas de luz.

## Cómo ejecutarlo con Docker

Con Docker abierto:

```powershell
docker compose run --rm --build app
```

Levanta PostgreSQL, descarga y valida los datos, los carga y muestra las 5 consultas.
La base de datos queda disponible en `localhost:5433` (usuario `postgres`, base `demanda`, sin
contraseña, accesible solo desde tu equipo). Para pararla:

```powershell
docker compose down
```

## Cómo ejecutarlo sin contenedor para el programa

Con Python 3.14 y la base de datos de Compose:

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\pip install -r requirements.txt
```

```powershell
docker compose up -d --wait db
```

```powershell
$env:DATABASE_URL = "postgresql://postgres@127.0.0.1:5433/demanda"
```

```powershell
.venv\Scripts\python -m src
```

```powershell
.venv\Scripts\python -m src.bd cargar
```

```powershell
.venv\Scripts\python -m src.bd consultas
```

Se puede elegir el periodo con `python -m src --desde 2025-01-01 --hasta 2025-12-31`.

## Cómo funciona

1. **Ingesta** (`python -m src`): demanda de Red Eléctrica y temperatura de Open-Meteo.
2. **Validación:** cada fila rechazada se guarda con su motivo (`vacio`, `fuera_de_rango`,
   `duplicado` o `dia_incompleto`) y los días sin dato válido se listan en `resumen.json`.
3. **Archivos:** `datos/demanda.csv`, `temperatura.csv`, `rechazados.csv` y `resumen.json`.
4. **Carga** (`python -m src.bd cargar`): 3 tablas ([esquema](sql/esquema.sql)), `dias`, `demanda` y
   `temperatura`. Sustituye los datos en una sola transacción.
5. **Análisis** (`python -m src.bd consultas`): [5 consultas](sql/consultas/) por tramo de temperatura,
   por mes, laborables frente a fin de semana, días de más consumo y cambio interanual.

## Pruebas

```powershell
.venv\Scripts\python -m pytest
```

No usan internet. Las de la base de datos solo se ejecutan si existe `TEST_DATABASE_URL`
(por ejemplo, `postgresql://postgres@127.0.0.1:5433/demanda`); trabajan en un esquema aparte y no
tocan los datos cargados. GitHub Actions las ejecuta todas en cada push.

## Tecnologías

Python 3.14, requests, pandas, PostgreSQL 16, psycopg, Docker Compose, pytest y GitHub Actions.

## Calidad de los datos (ejecución del 31-12-2026, periodo 01-01-2024 a 30-12-2026)

| Fuente | Leídos | Aceptados | Rechazados | Días sin dato |
|---|---|---|---|---|
| Demanda | 1095 | 1094 | 1 (día incompleto) | 1 |
| Temperatura | 1095 | 1095 | 0 | 0 |

## Lo que aprendí de la API de Red Eléctrica

- Máximo 366 días por petición.
- A veces devuelve días posteriores a los pedidos; sin filtrarlos aparecían 30 días repetidos.
- La fecha de actualización de un periodo largo puede ser anterior a la de sus últimos datos.

## Limitaciones

- La API no indica la unidad. Se ha comprobado que son MWh comparando los últimos días con el
  [gráfico de la web](https://www.ree.es/es/datos/demanda/evolucion), que está en GWh.
- Los días más recientes, tanto de demanda como de temperatura, pueden ser provisionales.
- La temperatura es la media simple de cinco ciudades (Madrid, Barcelona, Valencia, Sevilla y
  Bilbao), sin ponderar por población.
- Los festivos cuentan como días laborables.
- El aviso legal de Red Eléctrica se refiere a su web y no menciona la API, y Open-Meteo no aclara
  si un portfolio es uso no comercial. Por eso los datos descargados no se incluyen en el repositorio.

## Fuentes

- Red Eléctrica ([REData](https://www.ree.es/es/apidatos)), datos actualizados a 30-12-2026. Uso informativo
  y no comercial ([aviso legal](https://www.ree.es/es/aviso-legal)).
- [Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Se muestra la media de cinco ciudades.
