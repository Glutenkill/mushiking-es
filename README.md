# Mushiking: El camino al gran campeón — Traducción al castellano

Traducción no oficial al castellano (España) de **Kouchuu Ouja Mushiking: Greatest Champion e no Michi** (甲虫王者ムシキング グレイテストチャンピオンへの道, Game Boy Advance, Sega 2005).

- Traducción al español: **Glutenkill**
- Versión: **beta 1**
- Traducida directamente desde la ROM japonesa.

| | |
|---|---|
| ![Título](capturas/01-titulo.png) | ![Crear mazo](capturas/02-crear-mazo.png) |
| ![Presentación](capturas/03-presentacion.png) | ![Lista de bichos](capturas/04-lista-bichos.png) |
| ![Presentación del rival](capturas/05-presentacion-2.png) | |

## Cómo aplicar el parche

1. Consigue tu propia copia del juego japonés: `BK6J` (32 MB, CRC32 `7AC9FFBF`).
2. Aplica `parche/Mushiking ES beta1.bps` con Floating IPS / beat.
3. La ROM resultante debe tener CRC32 `4C7CB5DF`.

Este repositorio no incluye ninguna ROM del juego.

## Pendiente

- Cabecera de la pantalla de escanear cartas (gráfico no localizado).
- Caja de nombre que parpadea en japonés durante la animación de la habilidad del enemigo.
- Cartas «GET!!», iconos COM / «?» / trofeo del menú especial y pantalla de estado (mes, día, combates, victorias).
- Partida completa de prueba.

## Cambios

Ver [CAMBIOS.md](CAMBIOS.md).

## Estructura

- `es/` — guion en castellano (`bloqueNN.txt`, formato `ID|texto`) y tabla completa `guion_jp_es.csv`.
- `parche/` — parche BPS.
- `tools/` — herramientas de extracción, inserción y parcheo de gráficos (guía en `tools/LEEME.md`).
- `MUSHIKING_GLOSARIO.md` — glosario de términos.
- `MUSHIKING_MEMORIA_TECNICA.md` — notas técnicas del formato de la ROM.
