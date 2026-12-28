# Herramientas — Mushiking (GBA)

ROM base: `BK6J`, 32 MB, CRC32 `7AC9FFBF`. Texto en Shift-JIS terminado en 0, punteros absolutos de 32 bits.

Orden de la compilación (`build.sh NN`, rutas de trabajo en `/home/claude/w`):
1. `mh/aplica.py` — vuelca el guion (`es/bloque*.txt`) al CSV.
2. `mh/inserta.py` — reinserta los textos (reubica los que no caben).
3. `gfx/patch.py` y `gfx/ui_patch.py` — redibujan los gráficos LZ77 con texto en español.
4. `parche_bps.py original modificada salida.bps` — genera el parche.

Más detalles técnicos en `../MUSHIKING_MEMORIA_TECNICA.md`.
