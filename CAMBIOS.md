# Cambios

## Beta 0.9 (v96)
- Menú de Dr. Nebu: «Habilidad especial» ya no se corta.

## Beta 0.9 (v95)
- Seis textos de etiquetas de «ataque baja» traducidos.

## Beta 0.9 (v94)
- Cartel «¡VICTORIA!» fijo: letras del mismo tamaño y en amarillo con contorno, legible.

## Beta 0.9 (v92)
- Etiquetas pequeñas de campo: traducidas 7 más (segundo bloque de la tabla).
- Logo del HUD y carta: «Dr.NEBU Masters» (como en la carta).
- PENDIENTE (avisado por el jugador): animación del poder especial (p. ej. trueno de Devilman) con texto japonés; cartel «victoria total» fijo deformado; cartel «victoria total» tras 3 victorias seguidas; cartel japonés al guardar partida; algunos textos rojos parpadeantes; «Defensa» cortada arriba a la derecha; estados blancos pequeños bajo los círculos (ふつう etc.); contador «2ひき目».

## Beta 0.8 (v90)
- Traducida la escena final (carta GC, Ryota/Yuko/Honey/doctor Black), frases repetidas de torneos y 3 descripciones de bichos que seguían en japonés (+286 textos).

## Beta 0.8 (v89)
- «cuarto» sustituido por «despacho» (Mi despacho, Despacho secreto, etc.).
- Subidos herramientas, glosario, memoria técnica y CSV del guion (carpetas tools/ y docs/).

## Beta 0.8 (v88)
- Corrección importante: el paso de inserción de texto fallaba en silencio desde v80; ahora se incluyen todos los textos revisados (frases de combate en dos líneas, etc.).
- Teclado de nombre: minúsculas a-z (fullwidth) en lugar de las primeras filas de hiragana.
- Pendiente: contador «2ひき目» (compuesto en tiempo de ejecución), nombre por defecto «ああああああ».

## Beta 0.8 (v87)
- Cartel animado de victoria («大勝利!») y «勝利!» traducidos: «¡VICTORIA!».
- Logo «Dr.NEBU Maestros» del HUD de combate.
- Tabla de 52 nombres de bichos y avisos de las pantallas de cartas (sin comprimir): especies, versiones ESP., «Sin escanear», «Sin carta», «Sin cartas Mushi».
- «Bloqueo de habilidad / de efectos» en vez de «Sello de…».
- Frases de combate reescritas (≤20 caracteres por línea) para que no se corten en la burbuja.
- «Despacho» del Dr. Nebu en la frase de bienvenida del laboratorio.
- Descripciones de condición de las cartas («Tras un empate, ganas al piedra-papel-tijera», etc.) y encabezados «Detalle carta» / «Escanear carta Mushi / técnica».
- Pestañas «Bichos ⇄ Técnicas», ediciones de cartas (2003 Primavera… 2005 Primera Plus, «100 millones de cartas», «Gran Campeón»).
- Cartel de victoria animado «¡VI-CTO-RIA-!» (letras sueltas) y etiquetas pequeñas de efecto en el campo (Bloqueo, Apoyo, Contra, Especial, Aviso, Presión, Final, Bonus, Cura, Defensa, Empate, Caída).
- Pendientes conocidos: contador «2ひき目», banner rojo sobre la vida del enemigo, «わざカード/ムシカード» y algún rótulo suelto.

## beta 0.8
- Guion completo (≈33 000 textos) y fuente propia con acentos y signos españoles.
- Menús, opciones de elección (máx. 12 caracteres visibles), HUD, presentación de bichos, cartas, mazos, ventanas de confirmación, carteles y pantalla de derrota con gráficos redibujados.
- Crédito «Traducción: Glutenkill» en el título y al final de los créditos.

## v76
- Frases con el nombre del jugador acortadas (14) para que no se salgan de la caja.
- "Despacho" en vez de "cuarto" para el lugar del Dr. Nebu.
- Apodos gráficos de bichos especiales de rivales traducidos (14, p. ej. "Cuerno milagroso").
- ~43 rótulos de técnicas y bichos restantes traducidos; pantalla de derrota, pantalla de estado (SELECT), carteles de evento y "Afin.".
- "Laboratorio" en las opciones; etiquetas de tipo de habilidad acortadas (Especial / Súper / Final).
- Pendiente: rótulo "わざカード/ムシカード" del menú de cartas.

## Detalle v74
- Traducidos los apodos gráficos de los bichos especiales de rivales (14, p. ej. "Cuerno milagroso").
- Traducidos ~43 rótulos restantes de técnicas y bichos.
- "Laboratorio" en las opciones; etiquetas de tipo de habilidad acortadas (Especial / Súper / Final).
- Pendiente: rótulo "わざカード/ムシカード" del menú de cartas.

## Beta 0.9 (v99)
- Cartel fijo de victoria: ahora se lee «¡VICTORIA!» completo (antes salía «CTORIA!»).

## Beta 0.9 (v98)
- Cartel «¿Borrar los datos?» traducido (Sí/No).
- «Bienvenido a mi cuarto» y «Ven a mi cuarto cuando quieras».

## Notas de trabajo (2027-01-01, sin cambios en la ROM)
Pendiente de localizar (reportado por el usuario, v96):
- Cartel japonés al BORRAR partida guardada (menú de selección de partida, Select).
- Pantalla japonesa al pulsar Select en la selección de partida.
- «Vuelve a mi despacho» / «ven a mi despacho» (Ryoya/Vichen): cambiar a «cuarto» (solo estos).
- Carta de bicho rival «奇跡のツノ» (cabecera) sin traducir.
- Cartel «ムシカードなし / わざカードなし» (pantalla de cartas vacía): texto escalado en tiempo de ejecución, sin cadena SJIS en la ROM.
- «クリティカル!!» en la escena de campo: igual, no está en la ROM en SJIS.
- Logo HUD «Dr.NEBU Masters» en torneo: ROM correcta; falta confirmar en pantalla.
- Suciedad en el cartel de derrota (victorias/resultado, arriba).
- Secreto de Nobuk al bajar: texto en japonés.
Método: los savestates de mGBA se cargan en mi emulador tras parchear la cabecera (versión 0x01000007, BIOS 5A262303, CRC de la ROM); hay que hacerlos con la v96 para no arrastrar gráficos viejos. Rastreo de SWI 0x11 y CpuSet/DMA en el log del emulador.
