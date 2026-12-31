# Demanda eléctrica y temperatura en España — Diseño

## Para qué
Responder con datos: **¿cuánto sube el consumo eléctrico cuando hace mucho frío o mucho calor?**
Además, es un proyecto de portfolio de ingeniería de datos: ingesta, validación, pruebas, CI, SQL y Docker.

## Fuentes (comprobadas el 27-12-2026)
| Fuente | Dato | Condiciones | Comprobado al probar la API |
|---|---|---|---|
| [REData](https://www.ree.es/es/apidatos) | Demanda diaria nacional | [Aviso legal](https://www.ree.es/es/aviso-legal): publicación informativa y no comercial, citando la fuente y la fecha de última actualización, sin alterar los datos | Sin clave. Máximo 366 días por petición (HTTP 400). Sin datos: HTTP 502 |
| [Open-Meteo](https://open-meteo.com/en/terms) | Temperatura media diaria | Gratis solo no comercial, menos de 10.000 llamadas/día; [CC BY 4.0](https://open-meteo.com/en/licence) con enlace | Sin clave. Varias ciudades en una petición |

Dudas abiertas: el aviso legal de REE habla de su web y no nombra la API; Open-Meteo no dice si un
portfolio cuenta como no comercial. Por eso **los datos descargados no se suben a Git**.

## Alcance
**Parte 1:** descarga, validación, CSV locales, pruebas, CI y README.
**Parte 2:** PostgreSQL con 3 tablas (días, demanda, temperatura), 5 consultas y Docker Compose.
**Fuera:** predicción, paneles, datos horarios, datos por comunidad.

## Decisiones
- Temperatura: media simple de Madrid, Barcelona, Valencia, Sevilla y Bilbao. Si falta una ciudad, ese día no tiene temperatura.
- Periodo por defecto: desde el 01-01-2024 hasta ayer.
- **Un día solo vale si es anterior a la fecha de última actualización de REE**: el día de la actualización puede estar a medias.
- Nada se descarta en silencio: cada fila rechazada se guarda con su motivo, y los días que faltan se listan.
- Rangos plausibles (decisión propia, ajustable): demanda 300.000–1.200.000; temperatura −20 a 45 °C.
- La demanda se trata como MWh. La respuesta de la API no indica la unidad; confirmado el 31-12-2026 con el gráfico de la web de REE, en GWh.

## Alternativas consideradas
| Opción | Pros y contras | Resultado |
|---|---|---|
| Demanda + temperatura | Cruza dos fuentes y responde una pregunta clara | **Elegida** |
| Solo meteorología | Más fácil, pero demasiado simple | Descartada |
| Calidad del aire de Sevilla | Local, pero sin API confirmada | Descartada |

## Terminado (parte 1)
`python -m src` descarga y genera los CSV; `python -m pytest` pasa (mínimo 10 pruebas, sin red);
CI en verde; README con pregunta, ejecución, tecnologías, resultados (leídos, aceptados, rechazados),
limitaciones y atribución a las dos fuentes.

## Cambios tras la ejecución real (27-12-2026)
- REE puede devolver días posteriores a los pedidos: se filtran en cada tramo.
- «Fecha de última actualización de REE» es la del último día publicado, que se pide aparte:
  la de un periodo largo puede ser anterior a sus datos.
