# Demanda eléctrica y temperatura en España

[![Pruebas](https://github.com/danijimh2002-cloud/demanda-temperatura/actions/workflows/tests.yml/badge.svg)](https://github.com/danijimh2002-cloud/demanda-temperatura/actions/workflows/tests.yml)
![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
[![Licencia MIT](https://img.shields.io/badge/Licencia-MIT-green)](LICENSE)

Pipeline de datos que responde a una pregunta: **¿cuánto sube el consumo eléctrico cuando hace mucho
frío o mucho calor?** Descarga datos abiertos, los valida, los carga en PostgreSQL y los analiza con SQL.
Todo se ejecuta con un solo comando.

**Contenido:** [Resultados](#resultados) · [Arquitectura](#arquitectura) · [Inicio rápido](#inicio-rápido) ·
[Calidad de los datos](#calidad-de-los-datos) · [Pruebas](#pruebas) · [Limitaciones](#limitaciones) ·
[Fuentes](#fuentes-y-licencias)

## Resultados

Demanda diaria de lunes a viernes entre el 01-01-2024 y el 29-12-2026, comparada con la de los días
suaves (temperatura media de 15 a 20 °C):

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#2563eb"}}}}%%
xychart-beta
    title "Consumo de más frente a días de 15 a 20 °C (%)"
    x-axis ["menos de 10", "10 a 15", "15 a 20", "20 a 25", "25 o más"]
    y-axis "%" 0 --> 20
    bar [14.4, 8.0, 0, 6.1, 17.9]
```

| Temperatura media del día | Días | Demanda media diaria (GWh) | Diferencia |
|---|---:|---:|---:|
| Menos de 10 °C | 87 | 770 | **+14,4 %** |
| 10 a 15 °C | 240 | 727 | +8,0 % |
| 15 a 20 °C | 171 | 673 | referencia |
| 20 a 25 °C | 139 | 714 | +6,1 % |
| 25 °C o más | 145 | 793 | **+17,9 %** |

- **El consumo sube con el frío y con el calor.** En estos datos, el calor pesa más.
- **El fin de semana se consume un 13 % menos** que de lunes a viernes (634 frente a 730 GWh al día).
- **De los 10 días de mayor consumo, 9 son de julio** y 1 de enero.

Es una relación observada, no una prueba de causa: el análisis no separa festivos, actividad económica
ni horas de luz.

## Arquitectura

```mermaid
flowchart LR
    REE["Red Eléctrica<br/>demanda diaria"] --> I[Ingesta]
    OM["Open-Meteo<br/>temperatura de 5 ciudades"] --> I
    I --> V{Validación}
    V -->|aceptados| CSV[CSV]
    V -->|rechazados con motivo| R[rechazados.csv]
    CSV --> PG[(PostgreSQL)]
    PG --> SQL[5 consultas SQL]
```

Decisiones principales:

- **Nada se descarta en silencio:** cada fila rechazada se guarda con su motivo y los días sin dato se listan.
- **O todo o nada:** si una fuente falla no se escribe ningún archivo, y la carga es una sola transacción.
- **Repetible:** cargar de nuevo sustituye los datos, sin duplicarlos.

El diseño completo está en [docs/diseno.md](docs/diseno.md).

## Inicio rápido

Solo necesitas Docker:

```bash
git clone https://github.com/danijimh2002-cloud/demanda-temperatura.git
cd demanda-temperatura
docker compose run --rm --build app
```

El comando levanta PostgreSQL, descarga y valida los datos, los carga y muestra las cinco consultas.
La base de datos queda disponible en `localhost:5433` (usuario `postgres`, base `demanda`). No tiene
contraseña y solo acepta conexiones desde tu equipo: es una configuración para uso local. Para pararla:

```bash
docker compose down
```

<details>
<summary><strong>Ejecutarlo con Python en Windows (PowerShell)</strong></summary>

Con Python 3.14 y la base de datos de Compose:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
docker compose up -d --wait db
$env:DATABASE_URL = "postgresql://postgres@127.0.0.1:5433/demanda"
.venv\Scripts\python -m src
.venv\Scripts\python -m src.bd cargar
.venv\Scripts\python -m src.bd consultas
```

Para elegir el periodo: `python -m src --desde 2025-01-01 --hasta 2025-12-31`.

</details>

## Las cinco consultas

| Consulta | Pregunta que responde |
|---|---|
| [Por temperatura](sql/consultas/01_consumo_por_temperatura.sql) | ¿Cuánto sube el consumo con frío o con calor? |
| [Por mes](sql/consultas/02_consumo_por_mes.sql) | ¿Cómo evolucionan consumo y temperatura? |
| [Laborables y fin de semana](sql/consultas/03_laborables_y_fin_de_semana.sql) | ¿Cuánto baja el fin de semana? |
| [Días de más consumo](sql/consultas/04_dias_de_mas_consumo.sql) | ¿Qué tiempo hacía en los 10 días récord? |
| [Comparación interanual](sql/consultas/05_comparacion_interanual.sql) | ¿Cómo cambia cada mes frente al año anterior? |

## Calidad de los datos

| Motivo de rechazo | Cuándo se aplica |
|---|---|
| `vacio` | La fila no trae valor |
| `fuera_de_rango` | El valor no es plausible |
| `dia_incompleto` | El día de la última actualización, que puede estar a medias |
| `duplicado` | La fecha ya se había aceptado |

Ejecución del 31-12-2026 (periodo 01-01-2024 a 30-12-2026):

| Fuente | Leídos | Aceptados | Rechazados | Días sin dato |
|---|---:|---:|---:|---:|
| Demanda | 1095 | 1094 | 1 (`dia_incompleto`) | 1 |
| Temperatura | 1095 | 1095 | 0 | 0 |

Particularidades de la API de Red Eléctrica que el código resuelve:

- Admite como máximo 366 días por petición.
- A veces devuelve días posteriores a los pedidos; sin filtrarlos aparecían 30 días repetidos.
- La fecha de actualización de un periodo largo puede ser anterior a la de sus últimos datos.

## Pruebas

25 pruebas con pytest, sin acceso a internet. GitHub Actions las ejecuta todas en cada push, con un
PostgreSQL real para las de base de datos.

```powershell
.venv\Scripts\python -m pytest
```

En local, las 7 pruebas de base de datos solo se ejecutan si existe `TEST_DATABASE_URL` (por ejemplo,
`postgresql://postgres@127.0.0.1:5433/demanda`). Trabajan en un esquema aparte y no tocan los datos cargados.

## Estructura

```text
src/            ingesta, validación y carga
sql/            esquema y consultas
tests/          pruebas automáticas
docs/           diseño
compose.yaml    PostgreSQL y aplicación
```

## Limitaciones

- La API no indica la unidad. Se ha comprobado que son MWh comparando los últimos días con el
  [gráfico de la web](https://www.ree.es/es/datos/demanda/evolucion), que está en GWh.
- Los días más recientes, de demanda y de temperatura, pueden ser provisionales.
- La temperatura es la media simple de Madrid, Barcelona, Valencia, Sevilla y Bilbao, sin ponderar por población.
- Los festivos cuentan como días laborables.

## Fuentes y licencias

- **Demanda:** Red Eléctrica ([REData](https://www.ree.es/es/apidatos)), datos actualizados a 30-12-2026.
  Uso informativo y no comercial ([aviso legal](https://www.ree.es/es/aviso-legal)).
- **Temperatura:** [Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Se muestra la
  media de cinco ciudades.

El aviso legal de Red Eléctrica se refiere a su web y no menciona la API, y Open-Meteo no aclara si un
portfolio es uso no comercial. Por eso los datos descargados no se incluyen en el repositorio.

El código se publica bajo licencia [MIT](LICENSE).

## Autor

Daniel Jiménez Herrera · [GitHub](https://github.com/danijimh2002-cloud)
