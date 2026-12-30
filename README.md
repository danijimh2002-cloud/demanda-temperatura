# Demanda eléctrica y temperatura en España

¿Cuánto sube el consumo eléctrico cuando hace mucho frío o mucho calor?

Descarga la demanda diaria y la temperatura, las valida, las guarda en CSV, las carga en PostgreSQL
y las analiza con 5 consultas SQL. Faltan Docker Compose y escribir las conclusiones.

## Cómo ejecutarlo (PowerShell)

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\pip install -r requirements.txt
```

```powershell
.venv\Scripts\python -m src
```

```powershell
.venv\Scripts\python -m pytest
```

Los archivos quedan en `datos/`: `demanda.csv`, `temperatura.csv`, `rechazados.csv` y `resumen.json`.
Se puede elegir el periodo con `--desde 2025-01-01 --hasta 2025-12-31`.

## Base de datos

Con Docker abierto, arranca un PostgreSQL local (sin contraseña y accesible solo desde tu equipo):

```powershell
docker run -d --name demanda-postgres -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB=demanda -p 127.0.0.1:5432:5432 postgres:16
```

```powershell
.venv\Scripts\python -m src.bd cargar
```

```powershell
.venv\Scripts\python -m src.bd consultas
```

Hay 3 tablas ([esquema](sql/esquema.sql)): `dias`, `demanda` y `temperatura`. Cargar otra vez sustituye
los datos en una sola transacción. Las [consultas](sql/consultas/) responden: consumo por tramo de
temperatura, por mes, laborables frente a fin de semana, días de más consumo y cambio interanual.

Las pruebas de la base de datos solo se ejecutan si existe `TEST_DATABASE_URL`
(por ejemplo, `postgresql://postgres@127.0.0.1:5432/demanda`); la CI las ejecuta siempre.

## Tecnologías

Python 3.14, requests, pandas, PostgreSQL 16, psycopg, Docker, pytest y GitHub Actions.

## Qué se comprueba

Cada fila rechazada se guarda con su motivo: `vacio`, `fuera_de_rango`, `duplicado` o `dia_incompleto`
(el último día publicado puede estar a medias). Los días sin dato válido se listan en `resumen.json`.

## Resultados (ejecución del 29-12-2026, periodo 01-01-2024 a 28-12-2026)

| Fuente | Leídos | Aceptados | Rechazados | Días sin dato |
|---|---|---|---|---|
| Demanda | 1093 | 1093 | 0 | 0 |
| Temperatura | 1093 | 1093 | 0 | 0 |

## Lo que aprendí de la API de Red Eléctrica

- Máximo 366 días por petición.
- A veces devuelve días posteriores a los pedidos; sin filtrarlos aparecían 30 días repetidos.
- La fecha de actualización de un periodo largo puede ser anterior a la de sus últimos datos.

## Limitaciones

- La demanda se trata como MWh. La API no indica la unidad y no he podido confirmarla en la web.
- La temperatura es la media simple de cinco ciudades, sin ponderar por población.
- Los valores de temperatura más recientes pueden ser provisionales.
- El aviso legal de Red Eléctrica se refiere a su web y no menciona la API, y Open-Meteo no aclara
  si un portfolio es uso no comercial. Por eso los datos descargados no se incluyen en el repositorio.

## Fuentes

- Red Eléctrica ([REData](https://www.ree.es/es/apidatos)), datos actualizados a 29-12-2026. Uso informativo
  y no comercial ([aviso legal](https://www.ree.es/es/aviso-legal)).
- [Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Se muestra la media de cinco ciudades.
