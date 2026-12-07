# Componentes de la Propuesta A

Cada pieza con su anatomía, sus medidas y dónde va en la app. Los valores son los finales y salen de `tokens.css`. La clase de la app es la que existe hoy en las plantillas, y puedes cambiarle el CSS completo o renombrarla si lo necesitas, siempre en todas las plantillas a la vez. Los estados de cada pieza (puntero encima, foco, deshabilitado, vacío, error) están en `estados.md`.

## Estructura de página

### Página
- Fondo `--p-papel`. Texto `--p-texto` en `--p-font-texto` de `--p-t-base`, interlineado 1,5.
- Contenido con relleno de `--p-e6` arriba y `--p-e7` a los lados en el computador, `--p-e4` en el celular.
- Todo el contenido va en tarjetas o paneles blancos. El aire entre bloques se da con espacio (`--p-e4` entre tarjetas), nunca metiendo un recuadro dentro de otro.

### Barra de arriba (`base.html`, `.topbar`)
- Fondo `--p-blanco`, borde inferior de 1 px `--p-linea`, sin sombra.
- Computador (720 px o más). Alto 64 px, relleno 0 `--p-e7`, separación `--p-e6`. A la izquierda el logo `static/img/prodigy-negro.png` a 34 px de alto, que reemplaza el ícono y el texto "Panel de Scouting" (el texto queda como `alt`). En el centro la navegación. A la derecha el usuario.
- Celular. Alto 52 px, logo a 26 px de alto y el botón Menú que ya existe, en `--p-navy`.
- Navegación (`.nav-inline`). Un selector con fondo `--p-selector`, radio `--p-r-lg`, relleno `--p-e1` y separación de 2 px entre opciones. Cada opción en `--p-t-base` peso 500, color `--p-texto-2`, relleno 7 px `--p-e4`, radio `--p-r-md`. La abierta (`.active`) con fondo `--p-navy`, texto `--p-blanco` y peso 600.
- El menú del celular (`.menu-sheet`) es una hoja blanca con las mismas opciones en lista, la abierta en `--p-navy` con texto blanco.
- Usuario (`.topbar-user`). Círculo de 36 px con la inicial, fondo `--p-suave`, texto `--p-navy` peso 700. El nombre y el rol en `--p-t-sec` `--p-texto-2` junto al círculo.
- Buscador. La maqueta lo pinta (blanco, borde `--p-borde`, radio `--p-r-md`, 38 px de alto, 290 px de ancho, ícono de lupa y "Buscar jugador o partido" en `--p-texto-2`). Ponlo solo si la app ya tiene búsqueda de jugadores o partidos. Si no la tiene, anótalo en "Para Rafael".

### Encabezado de pantalla (`.page-head`)
- Título `h1` en `--p-font-titulo`, `--p-t-pantalla`, mayúscula, `--p-navy`, interlineado 1,15. En el celular `--p-t-pantalla-cel`.
- Contador junto al título (`.tier-count`). Anton `--p-t-nota`, fondo `--p-suave`, texto `--p-navy`, relleno 2 px 10 px, radio `--p-r-md`.
- La frase de apoyo debajo en `--p-t-base` `--p-texto-2`.
- Las acciones de la pantalla (botones) van a la derecha, alineadas con la base del título.

### Tarjeta o panel (`.card`, `section` con `h2`)
- Fondo `--p-blanco`, borde 1 px `--p-linea`, radio `--p-r-xl`, relleno `--p-e4` `--p-e5`, sin sombra.
- Título `h2` en `--p-t-titulo` peso 600 `--p-navy`, margen inferior `--p-e3`. Un complemento junto al título va en `--p-t-sec` `--p-texto-2` peso 400.

## Botones y etiquetas

### Botones (`.button`, `.button-link`, `button`)
- Todos miden 40 px de alto, relleno 0 `--p-e4`, radio `--p-r-md`, `--p-t-base` peso 600, sin salto de línea.
- Principal (`.primary`). Fondo `--p-navy`, texto `--p-blanco`, sombra `--p-s-boton`.
- Secundario (el de por defecto). Fondo `--p-blanco`, texto `--p-navy`, borde 1 px `--p-borde`.
- Peligro (`.danger`, Eliminar y Borrar). Como el secundario, con texto y borde `--p-peligro`. En la pantalla que confirma un borrado (`match_delete.html`, `player_delete.html`) el botón que borra va lleno, fondo `--p-peligro` y texto `--p-blanco`.
- Un botón dentro de la caja En vivo va con fondo `--p-blanco`, texto `--p-navy`, sin sombra y a todo el ancho.

### Etiqueta neutra (`.chip`)
- Fondo `--p-etiqueta`, texto `--p-texto` en `--p-t-sec` peso 500, relleno `--p-e1` 10 px, radio `--p-r-md`.
- Pequeña (`.chip.small`) en `--p-t-min`, relleno 2 px `--p-e2`.
- Con número (filtros activos). El número va en peso 700.
- Las etiquetas nunca llevan un color de la escala. Para una decisión se usa la pieza Decisión.

### Posición (`.pos-badge`)
- `--p-t-min` peso 700, texto `--p-navy`, fondo `--p-suave`, relleno 0 6 px, radio `--p-r-sm`, interlineado 1,7.

### Etiqueta En vivo (`.badge.live`)
- Fondo `--p-peligro`, texto `--p-blanco`, `--p-t-min` peso 700, relleno `--p-e1` 10 px, radio `--p-r-sm`, con un punto blanco de 6 px antes del texto. Dice "En vivo" y el minuto si la app lo tiene ("En vivo · 67'").

### Otras etiquetas (`.badge.sub`, `.badge.single`)
- Fondo `--p-etiqueta`, texto `--p-texto-2`, `--p-t-min` peso 600, radio `--p-r-sm`. "Solo 1 partido" e "Incompleto" van así.

## La nota

### Recuadro de nota (`.score`, `.token-rating`, `.sheet-rating`, `td.rating`)
- Fondo `var(--c)` y texto `var(--t)` del nivel (`n{{ rating | nivel }}`), Anton.
- Normal. `--p-t-nota`, alto 40 px, ancho mínimo 52 px, relleno 0 `--p-e2`, radio `--p-r-md`, centrado.
- Pequeño (en tablas, barras por sección, suplentes y cancha). `--p-t-nota-sm`, alto 28 px, ancho mínimo 46 px.
- En la cabecera de puntuar va la nota con "/5" pequeño en Poppins `--p-t-min` con opacidad 0,85. En las tarjetas va la nota sola, sin "/5".
- Sin nota, no se pinta el recuadro.

### Medidor de cinco barras
- Cinco barras de 6 px de ancho y alturas 6, 9, 12, 15 y 18 px, separadas 3 px, alineadas abajo, radio `--p-r-min`.
- Se encienden tantas barras como el nivel, en `var(--c)`. Las apagadas en `--p-barra-off`.

### Decisión
- Un cuadrito de 11 px con radio `--p-r-xs` en `var(--c)` y la palabra de la decisión al lado, `--p-t-sec` peso 600 `--p-texto`, separados 7 px.
- El color y la palabra van siempre juntos. Nunca el color solo.

### Tendencia (`.trend`)
- Sube con "▲ sube" en `--p-sube`, baja con "▼ baja" en `--p-peligro`, igual con "= igual" en `--p-texto-2`. Todas en `--p-t-min` peso 600.

### Escala completa (guía de notas)
- Cinco cuadros de 24 px con el número del nivel en Anton `--p-t-nota-sm`, fondo `var(--c)` y texto `var(--t)`, radio `--p-r-sm`, separados `--p-e1`, en orden 1 a 5. Antes la palabra "Nota" en `--p-t-min` `--p-texto-2`. Después, si aplica, "Sin puntuar" con un círculo blanco de 14 px y borde 2 px `--p-aro-claro`.

## Resumen (`overview.html`)

### Cifras (`.stat-strip`)
- Cuatro tarjetas en fila (dos por fila en el celular), relleno 14 px `--p-e4`, separación `--p-e4`.
- La cifra en Anton `--p-t-cifra` `--p-navy`, interlineado 1. Al lado su nombre en `--p-t-base` `--p-texto-2`, y el detalle ("12 sin identificar") en `--p-t-min` `--p-texto-2` a la derecha.

### Franja de decisiones
- Reemplaza a las etiquetas de "Todas las decisiones". Es un panel con título "Decisiones" y el complemento "N jugadores valorados".
- Una franja de 30 px de alto, radio `--p-r-md`, con un tramo por decisión (de A firmar a A descartar), cada uno de ancho proporcional a su conteo, separados 2 px, en `var(--c)` con el número en `var(--t)` `--p-t-sec` peso 700. Cada tramo enlaza a `/dashboard/decisiones`.
- Debajo la leyenda, una Decisión por tramo, separadas `--p-e5`.

### Tarjeta de jugador (`_player_card.html`, `.player-card`)
- Tarjeta blanca de relleno `--p-e4`, con dos zonas separadas por una línea de 1 px `--p-linea`.
- Arriba, en tres columnas. El círculo de 42 px con la foto o las iniciales (fondo `--p-suave`, texto `--p-navy` peso 700 `--p-t-sec`). El nombre en `--p-t-titulo` peso 600, debajo la posición, la edad y el equipo en `--p-t-min` `--p-texto-2`. A la derecha el recuadro de nota normal.
- Abajo, en una fila. El medidor de cinco barras, la Decisión y, empujada a la derecha, la Tendencia.
- Al pie, en `--p-t-min` `--p-texto-2`, el pie hábil, el valor de mercado, los partidos y la etiqueta "solo 1 partido" si aplica.
- En el resumen van de a tres por fila en el computador y una por fila en el celular.

### Caja En vivo
- Solo si hay un partido activo. Panel con fondo `--p-navy`, radio `--p-r-xl`, relleno `--p-e5`.
- La etiqueta En vivo, debajo el partido en `--p-t-titulo` peso 600 `--p-blanco`, debajo la competición y los conteos en `--p-t-sec` `--p-sobre-navy`, y el botón "Abrir la cancha" a todo el ancho.

### Lista de partidos (filas)
- Panel blanco. Cada fila con el partido en `--p-t-base` peso 600 y debajo la fecha y la competición en `--p-t-min` `--p-texto-2`. A la derecha las observaciones en `--p-t-sec` `--p-texto-2`. Filas separadas por 1 px `--p-linea` con relleno `--p-e3` 0.
- Es la pieza de `matches.html` y de "Últimos partidos".

## Ficha del jugador (`player_detail.html`)

### Cabecera
- Panel blanco en cuatro columnas. El avatar de 96 px (foto, o iniciales en Anton `--p-t-cifra` sobre `--p-navy` en `--p-blanco`) con un aro de 4 px blanco y otro de 3 px en `var(--c)` del nivel del jugador. El enlace "← Jugadores" en `--p-t-sec` `--p-texto-2`, el nombre en Anton `--p-t-pantalla` mayúscula `--p-navy`, y debajo las etiquetas neutras (posición, equipo, selecciones).
- El anillo de la nota. Un círculo de 120 px de diámetro, riel de 12 px en `--p-riel`, arco en `var(--c)` con punta redondeada que recorre la nota sobre 5, en el centro la nota en Anton `--p-t-cifra` `--p-navy` y debajo "de 5" en `--p-t-min` `--p-texto-2`. Al lado la Decisión y "Promedio de N partidos · M observaciones" en `--p-t-min` `--p-texto-2`, con la Tendencia.
- Los botones en columna, Editar (principal), Informe de perfil (secundario) y Eliminar (peligro).

### Evolución por partido
- Gráfica en SVG con la nota de cada partido, con los datos de notas por partido que la ficha ya trae.
- Franjas de fondo por decisión en `var(--c)` de su nivel con opacidad 0,10 y su nombre arriba a la derecha en `--p-t-min` peso 700 de su color.
- Línea en `--p-navy` de 3 px, puntos de radio 7 en `var(--c)` de la nota de ese partido con borde blanco de 3 px, la nota encima de cada punto en `--p-t-sec` peso 700 `--p-navy`, y la fecha abajo en `--p-t-sec` `--p-texto-2`.

### Promedio por sección
- Una fila por sección, en tres columnas (96 px para el nombre, la barra, el recuadro de nota pequeño). La barra mide 10 px de alto con riel `--p-riel`, radio 5 px y relleno en `var(--c)` al ancho de la nota sobre 5 (`--w`).
- Ponlo solo si la app ya calcula el promedio por sección. Si no, anótalo en "Para Rafael".

### Datos
- Una lista de dos columnas. Cada dato con su nombre arriba en `--p-t-min` `--p-texto-2` y el valor en `--p-t-base` peso 600, separados por 1 px `--p-linea` y relleno 6 px 0.

### Seguimiento
- Los estados de contacto que ya existen, en lista. Cada paso con un círculo de 22 px y su nombre en `--p-t-base`. Hecho, círculo `--p-navy` con ✓ o el número en blanco. El actual, círculo blanco con aro de 2 px `--p-navy` y el texto en `--p-navy` peso 600. Pendiente, círculo `--p-riel` con el número en `--p-texto-2`.
- El último contacto en `--p-t-sec` `--p-texto-2`.

### Resumen IA (`.ai-summary`)
- Fondo `--p-nota-ia`, radio `--p-r-lg`, relleno 10 px `--p-e3`. "Resumen IA" en `--p-t-min` peso 700 `--p-navy` y el texto en `--p-t-base` `--p-texto` con interlineado 1,55.

### Tablas (las de la ficha, `matches.html` y `users.html`)
- Sobre una tarjeta blanca. Encabezados en `--p-t-sec` peso 600 `--p-texto-2`, nunca en el tamaño mínimo.
- Filas del mismo alto, separadas por 1 px `--p-linea`, relleno `--p-e3` `--p-e4`.
- Cifras alineadas a la derecha con `font-variant-numeric: tabular-nums`. Las notas en su recuadro pequeño.
- En el celular cada fila pasa a tarjeta (la clase `.stack` que ya existe), con el nombre del dato a la izquierda en `--p-t-min` `--p-texto-2`.

## Cancha (`pitch.html`, también en `lineup.html`, `formation.html` y `substitution.html`)

### Campo (`.pitch`)
- Fondo en franjas horizontales de 47 px alternando `--p-cancha-a` y `--p-cancha-b`, borde 1 px `--p-cancha-borde`, radio `--p-r-xl`.
- Líneas del campo de 2 px en `--p-cancha-linea`.
- El nombre de cada equipo en su lado (`.pitch-team`) en `--p-t-min` peso 700 mayúscula `--p-texto-2`.

### Ficha del jugador en la cancha (`.token`)
- Un círculo de 32 px con el dorsal en `--p-t-base` peso 700. Reemplaza a la camiseta (`.shirt`), que sale.
- Sin puntuar. Fondo `--p-blanco`, texto `--p-navy`, aro de 3 px en el color del equipo (`var(--shirt)`, que pone `kits.py`) y sombra `--p-s-ficha`. Si el color del equipo es blanco o muy claro (luminosidad sobre 0,85), el aro va en `--p-aro-claro`.
- Puntuado. Fondo `var(--c)` del nivel, texto `var(--t)`, con el mismo aro del equipo.
- La nota (`.token-rating`) al lado del círculo, arriba a la derecha, en un recuadro blanco con borde 1 px `--p-borde`, radio `--p-r-sm`, `--p-t-min` peso 800 `--p-navy`.
- El nombre debajo del círculo en `--p-t-sec` (13 px, nunca menos) peso 600 `--p-navy`, con un halo blanco para que se lea sobre las franjas.
- Sin identificar. Círculo con fondo blanco al 60% y borde punteado de 2 px `--p-punteado`, texto `--p-texto-2`.
- Entró de cambio (`.token-sub`). Una flecha pequeña en `--p-texto-2` junto al círculo.

### Debajo de la cancha
- La guía de notas (pieza "Escala completa").
- El aviso "Toca un jugador para puntuarlo" en `--p-t-sec` `--p-texto-2`.
- Los botones "Cambio · <equipo>" son secundarios de 36 px de alto.
- Suplentes (`.bench`). El título en `--p-t-min` peso 700 mayúscula `--p-navy`. Cada suplente es una etiqueta blanca con borde 1 px `--p-linea`, radio `--p-r-md`, el dorsal en peso 700 y, si tiene nota, su recuadro pequeño.

### Barra del partido en el celular (`_match_bar.html`, `.matchbar`)
- Fondo `--p-blanco`, borde inferior 1 px `--p-linea`. Flecha de volver en `--p-navy`, el partido en `--p-t-titulo` peso 600 `--p-navy`, debajo la competición y la fecha en `--p-t-sec` `--p-texto-2`, y a la derecha el minuto en la etiqueta En vivo y el menú "⋯".

## Puntuar (`evaluation.html` y `scoring.js`)

### Cabecera del jugador
- El dorsal en un cuadro de 44 px de fondo `--p-navy`, Anton `--p-t-nota` `--p-blanco`, radio `--p-r-lg`. El nombre en `--p-t-titulo` peso 700, el equipo y la posición en `--p-t-sec` `--p-texto-2`. A la derecha la nota en su recuadro normal con "/5".
- El perfil ("Perfil Extremo · cambiar") en una tarjeta blanca de una línea, con "cambiar" como enlace subrayado en `--p-texto-2`.

### Secciones del perfil (`.tabs`)
- Selector con fondo `--p-selector`, radio `--p-r-lg`, relleno `--p-e1`, separación 2 px. Cada opción con el nombre en `--p-t-sec` peso 600 `--p-texto-2` y debajo el avance ("✓ 5/5") en `--p-t-min`. La abierta con fondo `--p-blanco`, texto `--p-navy` y sombra `--p-s-opcion`.

### Criterio y botones de puntuar (`.criterion`)
- Cada sección en una tarjeta blanca, con su título numerado en `--p-t-titulo` peso 700 `--p-navy` y a la derecha su nota en recuadro pequeño.
- Cada criterio con su número en `--p-t-min` `--p-texto-2` y su nombre en `--p-t-base` peso 600.
- Cinco botones (1 a 5) de 44 px de alto, fondo `--p-blanco`, borde 1 px `--p-borde`, radio `--p-r-md`, el número en `--p-t-base` peso 700 `--p-texto`, y una línea inferior de 4 px en el color de su nivel (`var(--c)` de `.n1` a `.n5`). El escogido va lleno de `var(--c)` con el número en `var(--t)`. Antes de los cinco, el botón de borrar la nota (un guion corto), sin borde y en `--p-texto-2`.

### Barra de acciones de abajo
- Fondo `--p-blanco`, borde superior 1 px `--p-linea`. Atrás (secundario cuadrado de 52 px con "←"), en el centro "✓ Guardado" en `--p-t-sec` `--p-texto-2`, y Siguiente (principal).

## Formularios (`_player_form.html`, `match_new.html`, `login.html`, `password.html`, `users.html`)
- El nombre de cada campo encima del campo, en `--p-t-sec` peso 600 `--p-texto`, con separación `--p-e1`.
- Campos de 40 px de alto (las áreas de texto, mínimo 96 px), fondo `--p-blanco`, borde 1 px `--p-borde`, radio `--p-r-md`, relleno 0 `--p-e3`, texto `--p-t-campo`.
- Selectores (`select`) iguales a los campos, con la flecha en `--p-texto-2`.
- Casillas y radios con `accent-color: var(--p-navy)`.
- Selector de color de equipo (`input[type=color]`), cuadro de 40 px con radio `--p-r-md` y borde `--p-borde`.
- Las ayudas debajo del campo en `--p-t-min` `--p-texto-2`.
- El botón Guardar va junto al último campo, alineado a la izquierda con los campos. Cancelar a su lado, secundario.
- Si el formulario va en dos columnas, sus primeros renglones arrancan a la misma altura.
- Los grupos de campos van en tarjetas con su título de tarjeta, nunca en recuadros dentro de recuadros.

### Acceso (`login.html`)
- Tarjeta blanca de 380 px de ancho centrada sobre `--p-papel`, relleno `--p-e7`, con el logo negro de Prodigy a 40 px de alto arriba, el título "Panel de Scouting" en `--p-t-titulo` peso 600 `--p-navy`, los dos campos y el botón Entrar principal a todo el ancho.

## Filtros (`_filters.html`, `.filters-box`)
- Un panel blanco plegable. El resumen "Filtros" en `--p-t-base` peso 600 `--p-navy` con la etiqueta pequeña de cuántos hay activos. Adentro los campos del formulario en una fila que baja en el celular, y "Limpiar" como enlace `--p-texto-2`.

## Piezas de las pantallas sin maqueta

Están armadas con los mismos tokens, para que ninguna pantalla se quede con el estilo de hoy.

### Botón pequeño (`.chip-button`)
- 32 px de alto, relleno 0 `--p-e3`, fondo `--p-blanco`, borde 1 px `--p-borde`, radio `--p-r-md`, `--p-t-sec` peso 600 `--p-navy`. La variante `.danger` con texto y borde `--p-peligro`.

### Observaciones (`.timeline`, en `player_detail.html` y `match_detail.html`)
- Una lista de filas dentro de un panel blanco, separadas por 1 px `--p-linea` con relleno `--p-e3` 0.
- A la izquierda el minuto (`.min`) en una columna de 48 px, `--p-t-sec` peso 700 `--p-navy`. Después el texto de la observación en `--p-t-base` `--p-texto`, y la cita (`.quote`) en `--p-t-sec` `--p-texto-2`. Las etiquetas del partido o del cambio van como etiquetas pequeñas.
- Agrupadas por partido (`.match-group`), cada grupo con el partido como título de tarjeta.

### Pasos de un asistente (`.steps`, en `match_new.html`, `lineup.html` y `formation.html`)
- Una fila de pasos numerados con el círculo de 22 px de la pieza Seguimiento (hecho en `--p-navy`, actual con aro `--p-navy`, pendiente en `--p-riel`) y el nombre del paso en `--p-t-sec`, unidos por una línea de 1 px `--p-linea`. En el celular se ve solo el paso actual con "Paso N de M".

### Aviso (`.callout`, `.callout.warn`)
- Panel con fondo `--p-nota-ia`, radio `--p-r-md`, relleno `--p-e3` `--p-e4`, un ícono de alerta en `--p-navy` y el texto en `--p-t-base` `--p-texto`. No lleva amarillo ni ningún color de la escala.

### Mini cancha (`.mini-pitch`, en `formation.html`)
- La pieza Campo en pequeño, con los puntos de cada jugador en el color del equipo (`var(--shirt)`) y aro `--p-aro-claro` cuando ese color es blanco o muy claro.

### Selección en tablas (`.pick-cell`)
- La casilla en la primera columna con `accent-color: var(--p-navy)`. Con filas escogidas aparece la barra de acciones (`.bulk-bar`), un panel blanco fijo abajo con cuántas hay y sus botones.

## Íconos (`_icons.html`)
- Trazo en `currentColor`, 20 px en botones y 22 px en la barra. Nunca con un color propio.
