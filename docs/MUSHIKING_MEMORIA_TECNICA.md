# Mushiking (GBA): memoria técnica
Estado: **V** verificado (análisis de la ROM) · **P** provisional · **?** pendiente

## ROM
| Dato | Valor | Estado |
|---|---|---|
| Cabecera | MUSHIKING GC, BK6J, fabricante 8P | V |
| Tamaño | 33.554.432 bytes | V |
| CRC32 | 7AC9FFBF | V |
| SHA-1 | af1908198aeb5e8e0f1d9d5c3ecdbefef6afc462 | V |
| Volcado limpio (frente a No-Intro) | sin comprobar | ? |

## Texto
- Shift-JIS (cp932), sin comprimir, terminado en `00`. **V**
- Punteros absolutos de 32 bits (`0x08000000 + offset`). **V**
- Zonas con guion: `0x370000-0x4A0000` y `0x8B0000-0x8C0000`. **V**
- Códigos: `\n` salto; `*n` nombre; `*c0-2` color; `*s0-3`, `*y` velocidad o efecto (**P**); `*k1`, `*k2` sufijo de tratamiento tras el nombre (**P**). También hay `*S2`, `*y１`, `*y２`: revisar, no corregir sin comprobar (**?**).
- Líneas: casi todas de 19 caracteres o menos, 1 o 2 líneas. Límite real de cada caja sin confirmar. **?**

## Fuente y dibujado
- 12×12, 4 bpp lineal, en `0x1E3AC58`; 16 letras por fila (96 bytes por línea de píxeles, 72 bytes por letra). **V**
- Tabla de 787 códigos SJIS (u16) en `0x8964F0`. Búsqueda lineal. **V**
- Carácter ausente: `f6cc` usa `？`. **V**
- Dibujado: `f598` (llamada desde `f824`, `f8a0` y `fa32`) y `f6cc` (llamada desde `fac2`). Las dos leen la fuente. **V**
- `f8a0` lee siempre 2 bytes por carácter. **V**
- No hay tildes, ñ, ü, ¿ ni ¡. **V** en esta fuente. Otras fuentes: **?**

## Espacio libre
- `0x1ED904C` (1.077.432 bytes a `00`) y `0x1FE3738` (100.552). **P**: hay valores que parecen punteros a esa zona; comprobar antes de usarla.

## Letra de parejas (comprobada en juego por el usuario en la selección chico/chica: V)
Resuelve: ancho de 19 caracteres y falta de signos españoles.
- Texto en ASCII, 1 byte por letra; cada pareja ocupa una celda de 12 px. Máximo previsto: 36 letras por línea.
- Fuente de 96×96 parejas en `0x1ED91D8` (fila 563 de la hoja original; índice = 9008 + pareja). No hubo que tocar `f598` ni `f6cc`. **V** (render estático)
- Rutina de búsqueda en `0x1ED904C`; salto intermedio en `0xF84C`. Sustituye los bucles en `0xF840`, `0xF8FA`, `0xF9E4`, `0xFA74`. **V** (desensamblado)
- Tramos entre códigos de longitud par (se rellena con espacio). `*` no puede ser letra.
- Signos en códigos libres (ver `letra.py`). **V**
- Textos largos: reubicados desde `0x1F7C000` y punteros actualizados. **V** (estructura)
- La zona a ceros termina en `0x1FE0104`; límite usado `0x1FE0100`.
- Antes de un código de color o velocidad, un tramo impar deja un hueco: `ajusta()` mueve un signo o espacio al otro lado. **V**
- Traducciones por bloques en `guion/bloqueNN.txt` (`id|texto`); `aplica.py` las copia al CSV (incluidas las repetidas) y valida saltos, códigos y largo (36). `<vacio>` = cadena vacía.
- Flujo: `aplica.py guion.csv guion/*.txt` y luego `inserta.py original.gba guion.csv salida.gba`.
- Sufijos ちゃん, くん, さん vaciados (`379BF8-379C08`): probar en juego. **?**
- `37A877` es un puntero falso a mitad de cadena: no traducir.
- Sin comprobar: introducción de nombre, nombre por defecto, posibles otras fuentes. **?**

## Herencia de proyectos anteriores
Disponible solo `Gba.zip` (Wizardry Summoner, GBA). **No hay acceso a las conversaciones ni a los proyectos de SNES.**

| Recurso | Uso en Mushiking | Estado |
|---|---|---|
| `parche.py` (BPS) | Adaptado: `parche_bps.py`, probado con datos sintéticos | V |
| `extrae.py` (punteros) | Método reutilizado; reescrito para SJIS: `extraer.py` | V |
| `lee.py` (formato de guion) | Sustituido por CSV | P |
| `construye.py` (ancho variable, tildes) | Sirve el método; direcciones no válidas | P |
| `tabla.py`, `nombres.s`, paletas, intro | No aplicables | V |
| `desensambla.py` | Requiere capstone, no instalado; sustituido por `desensambla_thumb.py` | V |
| `emu.c` | Requiere libmgba; además no se hacen pruebas de juego | V |
| Atlas | `.exe` de Windows; inserción prevista con Python | P |
| Cartographer | No necesario: extracción ya hecha | V |
| WindHex32 | Inspección manual en Windows | P |

## Problemas y soluciones
- Filtrar solo cadenas con kana omitía textos de kanji o signos (p. ej. `熱血甲虫`). Se incluyen también. **V**
- Sin `arm-none-eabi` ni capstone: desensamblador propio y ensamblado con libLLVM (`asm.py`). **V**

## Pendiente
- Textos sin puntero, fuera de las dos zonas, solo en caracteres latinos o dibujados como gráficos.
- Entradas de depuración (terminan en ハニ): identificar.
- Posibles falsos positivos en las zonas `0x370000` y `0x8B0000`.

## Procedimiento
- Trabajar sobre copia de la ROM. Orden de comenzar recibida.
- No hacer pruebas de juego: las hace el usuario.
- Antes de insertar, comprobar que cada entrada conserva sus códigos.

## Herramientas (MUSHIKING_herramientas.zip)
- `python3 extraer.py rom.gba guion.csv`
- `ROM=rom.gba python3 desensambla_thumb.py f824 f8a0`
- `ROM=rom.gba python3 fuente.py` (genera `f.png`; requiere Pillow)
- `python3 parche_bps.py original.gba modificada.gba parche.bps`
- `python3 inserta.py original.gba guion.csv salida.gba` (usa `asm.py` y `letra.py`; necesita libLLVM, Linux)

## Estado (v0.5)
- Bloques 01-07 en `guion/`. Siguiente: desde `0x386060`.
- Algunos textos de combate usan tabulador en vez de `*` (`\tc1`, `\tc0`): `inserta.py` y `aplica.py` ya los admiten. Pendiente de probar en juego.
- Cadenas cortas tipo furigana sobre los apodos de insectos: `<vacio>`.
- Entradas que empiezan a mitad de frase son punteros falsos: no traducir.

## Actualización final (v31)
- Estado: 33.441 textos con español; zonas 0x370000-0x4A0000 y menús 0x8B0000 traducidas. Sin líneas >36 caracteres. No probado en juego por mí (solo comprobaciones estructurales).
- Pendiente sin traducir (intencional): fragmentos (ids a mitad de cadena), cadenas de depuración (flags/eventos), etiquetas de un kanji, datos binarios (0x384860).
- Lecciones: memcpy de longitud fija; datos binarios en 0x384860 no se tocan; ids-fragmento se omiten; `*y１`/`*y２` es UN código (usar `*y１` + ASCII); la secuencia de códigos (incl. \n) debe coincidir en orden con el JP; fuente 12x12 sin º ª ~ = _ “ ” ni dígitos de ancho completo; auto.py reutiliza traducciones de variantes kanji/hiragana (normalización con pykakasi) adaptando \n y *y iniciales/finales.
- Pipeline: bloques en mh/guion/bloqueNN.txt (id|texto) -> aplica.py -> inserta.py -> ROM.

## Apéndice gráfico (v34–v44)
- Filtro de punteros falsos en `inserta.py`: solo se reubican punteros situados en `<0x8c0000` o `>=0x1eb0000`; los 56 falsos de 0x8c0128–0x8c6e04 (datos) corrompían gráficos.
- Registros de 40 bytes sin puntero propio (0x8b48e8/0x8b50e0, 0x8b3bc8/0x8b3da8): se escriben en sitio con `inserta.encode`.
- Tilesets sin puntero absoluto (0x1afbf44, botones 0x18aa…, sprites): el flujo recomprimido debe caber en sitio (se liberan tiles JP a cero). Copias idénticas en ROM: se parchean todas buscando los bytes comprimidos originales.
- Botones (sprites 4bpp, 2×32×16): 0x18aa0c0 Detalle, 0x18aa21c Cancelar, 0x18aa35c Aceptar, 0x18aa4a0 Lista, 0x18aa5d4 Estado.
- Carteles inferiores de combate: sprites 32×16 ×3 a partir de 0x99c144, paso 768 bytes (k=-2..7: especial, bien, vaya, empate, superhab., hab. final, tu bicho, tu 2.º, rival, 2.º rival).
- Nombres de bichos/personajes/etiquetas HUD: 97 flujos LZ de 640 bytes (lista en gfx/names.pkl) + tablas raw A=0x104e0b0 (alineada derecha) y B=0x1055d98 (izquierda), registros de 0x280 bytes.
- Pestañas del teclado de nombre: 26 flujos de 384 bytes (0x1af7db8–0x1af93bc), 4 textos × estados.
- Caja "¿Es correcto?": flujos 0x1b03ae8 y 0x1b0405c (4864 bytes, lienzo 152×64).
- 月/日 de las cajas de cumpleaños: tiles 185/186/217/218 y 187/188/219/220 de 0x1afbf44 (BG1).
- Pendiente (compuesto en tiempo de ejecución o por tablas no localizadas): epítetos de bichos de la presentación y etiqueta "つよさ", banner de lugar y fecha 月/日 del mapa, HUD つよさ/ひきめ, cabeceras "カードをスキャン", pantalla de derrota, cartas, menú de mazos, quiz (0x8ac49b…, 0x8b000d–0x8b39cd), botones サクジョ/ススム/ライセンス/バージョン/エントリーをぬける, línea de créditos ya añadida (8B..386E54).

## Actualización final (v65)
- Pointer fix en `inserta.py`: se aceptan punteros en 0x8c0000–0x1eb0000 si ≥2 palabras vecinas (±32 B) apuntan a zonas de guion (reubica ~180 textos).
- Opciones de elección: límite visible de 12 caracteres (`mh/opciones.py`, 141 ids). Fuente sin «ª».
- Gráficos nuevos en `gfx/ui_patch.py`: epítetos 0x1062200, carteles 0x1e542a8…, lista de bichos 0x106eabc, confirmaciones 0x18cca00 (¿Guardar?/¿Borrar?), carteles de evento 0x1e6ade8/0x1e6af88, etiquetas de tipo 0x99ebd0…, botones SEL 0x1e61b88…, «Afin.» 0x1893f38/0x1896818 (BG, 56×16 desde la fila 1), derrota 0x1b23d78 (戦→Cmb.), 0x1b23e38 (勝→Vic.), 0x1b1e0b8 (ざんねん→¡Ánimo!, 96×24, 6 sprites).
- HUD enemigo «Fza»: tiles 0x946aac/0x946acc/0x946aec.
- `cuadrados` rellena a cero 0x8d1000–0x8d1424.
- Pendiente conocido: caja de nombre (sprite 32×16 dibujado en ejecución), cabecera «ムシカードをスキャン», cartas GET!!, iconos COM/?/trofeo, pantalla de estado, «セーブしています».
- Nombres de bichos cotejados con Pixiv Dic (géneros); «Ciervo dorado» = Allotopus rosenbergi.
