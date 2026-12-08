# Plan de la identidad Prodigy, Propuesta A

Se sigue en este orden y se marca cada casilla al terminarla. Cada pantalla se da por hecha cuando pasa las dos pruebas de `.claude/skills/identidad-prodigy/verificacion.md`.

## Fase 1. Preparación
- [x] Leer `.claude/skills/identidad-prodigy/SKILL.md` y sus archivos, y mirar las cuatro capturas de `pantallas/`
- [x] Crear una rama para el trabajo
- [x] Copiar `fuentes/*.woff2` a `scouting_bot/dashboard/static/fonts/` y `logos/prodigy-negro.png` a `scouting_bot/dashboard/static/img/`
- [x] Poner `tokens.css` al principio de `dashboard.css` y quitar `--green-*`, `--border`, `--text`, `--muted` y `--danger`
- [x] Crear `rating_level` en `models.py` con el mismo cálculo de `decision_for_rating`, hacer que esta la use y registrar el filtro Jinja `nivel`
- [x] Correr `pytest` y confirmar que sigue pasando

## Fase 2. Piloto con maqueta (contra su captura)
- [x] `base.html`, barra de arriba, navegación y usuario
- [x] `_icons.html`
- [x] `_player_card.html`
- [x] `overview.html`
- [x] `player_detail.html`
- [x] `_match_bar.html`
- [x] `pitch.html` (la camiseta sale y entra el círculo)
- [x] `evaluation.html` y `scoring.js`

## Fase 3. Piloto sin maqueta, uno de cada tipo
- [x] `matches.html` con `_filters.html` (lista)
- [x] `player_new.html` con `_player_form.html` (formulario)
- [x] `login.html` (acceso)
- [x] Correr el chequeo sobre las pantallas de las fases 2 y 3 y dejar sus capturas en `docs/identidad-prodigy/capturas/`
- [x] DETENERSE. Avisar que el piloto está listo para la revisión de SKIP y esperar su visto bueno antes de la fase 4

## Fase 4. El resto (contra la piloto de su tipo)
- [x] `players.html`
- [x] `decisions.html`
- [x] `squads.html`
- [x] `squad_detail.html`
- [x] `match_detail.html`
- [x] `match_new.html`
- [x] `lineup.html`
- [x] `formation.html` y `kits.js`
- [x] `substitution.html`
- [x] `player_edit.html`
- [x] `player_merge.html`
- [x] `player_delete.html`
- [x] `match_delete.html`
- [x] `users.html`
- [x] `password.html`
- [x] `not_found.html` y `forbidden.html`
- [x] `profile_report.html`, `profile_report_empty.html` y `profile_report_text.html` (sin tocar la hoja del informe)

## Fase 5. Verificación completa
- [ ] El chequeo sale con 0 en todas las rutas, a 1.440 y a 390 (queda una sola falla, la letra de la hoja del informe; ver "Para Rafael")
- [x] Cada pantalla comparada con su referencia, máximo tres vueltas
- [x] `dashboard.css` sin colores fuera de `:root` y sin las variables viejas
- [x] `pytest` pasa
- [x] La sección "Para Rafael" está completa

## Para Rafael

Lo que el agente no pudo resolver sin inventar. Una línea por punto, con la plantilla, qué pasó y qué se necesita.

Estado al 7-dic-2026: fases 1 a 5 hechas. Rafael pidió terminar la fase 4 antes de mezclar para que producción no quede con pantallas a medias. Queda una falla del chequeo por decidir (la hoja del informe, abajo).

- `base.html`, buscador de la barra. Decidido por Rafael el 7-dic-2026: busca jugadores y equipos. Dice "Buscar jugador o equipo" y lleva a la lista de jugadores con la búsqueda por nombre o equipo que ya existía (`/dashboard/jugadores?q=`). Se ve desde 1.200 px de ancho; en pantallas más angostas la búsqueda sigue en los filtros de Jugadores.
- `player_detail.html`, Promedio por sección. Decidido por Rafael el 7-dic-2026: se construyó con los mismos números del informe de perfil (`profile_report.section_averages`). Toma el perfil con el que se puntuó al jugador la última vez y promedia cada sección sobre todos los partidos puntuados con ese perfil, con un decimal y el redondeo del informe. Un jugador sin ficha puntuada por perfil no lleva el panel.
- `player_detail.html`, tendencia y "Promedio de N partidos" de la cabecera. La ficha no calcula la tendencia (solo las tarjetas) y la nota que muestra es la última, no un promedio. La cabecera dice "N partidos · M observaciones" sin la palabra promedio y sin tendencia.
- `player_detail.html`, Evolución por partido. Usa el historial de valoraciones que la ficha ya trae (un punto por valoración, no por partido). El eje empieza medio punto debajo de la nota más baja y termina en 5. Con menos de dos valoraciones no se pinta.
- `player_detail.html`, Seguimiento. Los pasos son los cuatro estados del embudo (Contactado a Acuerdo). "Sin contactar" y "Descartado" no son pasos y quedan como etiqueta y botón pequeño.
- Decisiones antiguas. Decidido por Rafael el 7-dic-2026: toman el color de la escala. Avanzar va con el nivel 5 (A firmar), Seguir observando con el 2 (A seguir) y Descartar con el 1 (A descartar), en `models.LEGACY_DECISION_LEVELS`. En la franja del resumen suman al tramo de su nivel. Pendiente y "Sin valorar" no son una decisión tomada y siguen neutras. Falta confirmar que Avanzar va en el 5 y no en el 4.
- `overview.html`, orden. La maqueta pone las cifras arriba de las tarjetas. Antes las tarjetas iban primero y una prueba lo exigía (`test_overview_leads_with_featured_players`). La prueba se ajustó al orden de la maqueta.
- `overview.html`, caja En vivo. Sale solo si el partido activo está entre los cinco últimos, que es lo que el resumen ya trae. No muestra el minuto porque el resumen no lo tiene.
- `_match_bar.html`. La etiqueta dice "En vivo" sin minuto (la barra no recibe el reloj) y debajo del partido va el conteo de puntuados que la app ya mostraba, no la competición y la fecha de la maqueta.
- Coma decimal. El filtro `valoracion` escribía las notas con punto (4.5). Ahora las escribe con coma (4,5) en todo el panel, también en las pantallas de la fase 4. El Excel y el bot no cambian.
- `pitch.html`, equipo sin color escogido. El aro del local va en gris claro (`--p-aro-claro`, porque su color por defecto es blanco) y el del visitante en azul Prodigy (`--p-navy`) en lugar del azul `#1e3a8a` que tenía la camiseta, porque ese color no está en los tokens. Los suplentes ya no llevan el color del equipo.
- `login.html`, chequeo. Sale la falla `fuentes` ("Anton o Poppins no cargaron") porque la pantalla de acceso no tiene ningún texto en Anton (su ficha pide el título en Poppins), y el navegador no carga una fuente que no se usa. No se corrigió para no poner Anton donde la ficha no lo pide. Aceptada por Rafael el 7-dic-2026: es la única falla conocida del chequeo.
- `evaluation.html`. El botón de borrar la nota (guion) ahora se ve siempre, como en la maqueta. Antes se ocultaba cuando la ficha iba por secciones.
- `profile_report.html`, chequeo. Es la única falla que queda en el rastreo completo (37 páginas, 1.440 y 390): `familia Liberation Sans` en los textos de la hoja del informe (16 renglones del reporte, todos en `/dashboard/jugadores/<id>/informe`). La hoja es la del PDF y la regla 10 prohíbe tocarla, así que la letra se queda. El contenedor lleva `data-identidad-exenta`, que en el chequeo exime los colores pero no la familia de letra. Se necesita decidir: aceptar la falla como conocida, o que el chequeo también exima la familia dentro de `data-identidad-exenta` (un cambio de una línea en `revisar_identidad.py`, que no se hizo para no aflojar el chequeo sin permiso).
- `profile_report.html`, hoja en pantalla. `dashboard.css` anula dentro de `.pr-sheet` sus propias reglas de títulos, párrafos, enlaces y tablas (con `:where`, para que pierdan contra cualquier regla de `profile_report.css`). El PDF no carga `dashboard.css`, así que no cambia.
- `revisar_identidad.py`. Se agregó `/excel$` a las rutas que el rastreo salta: la descarga del Excel de una selección tumbaba el chequeo ("Download is starting").
- `match_detail.html` y `squad_detail.html`. La etiqueta En curso y la categoría salieron del título (dentro del `h1` heredaban Anton a 12 y 13 px) y van en un renglón propio encima o debajo.
- `squad_detail.html`. La tabla sigue siendo la del Excel de Central (mismas columnas y textos, Seguimiento en mayúsculas). Solo la Valoración pasa a recuadro de nota pequeño.
- `users.html`, estado. "Activo" usaba la etiqueta roja de En vivo. Ahora es una etiqueta neutra azul claro, porque el rojo queda solo para En vivo, errores y borrar.
- `_player_form.html`. Las opciones de Valoración se leen con coma (4,86 / 5). El valor que se envía no cambia.
- Aviso de contraste. El chequeo avisa (no reprueba) contraste 3,91 en el texto blanco sobre `--p-n1`, en cualquier nota de nivel 1. Es el color del token aprobado.

## Revisión de SKIP (7-dic-2026)

SKIP revisó el piloto completo contra las cuatro pantallas aprobadas, con el director de diseño y el auditor de UX, sobre una base local con datos ficticios. Lo que se corrigió en la rama `fix/revision-identidad-skip` es esto.

- `formations.py`, cancha. Entre el arquero y su defensa quedaban 42 px a 390 de ancho, y la nota del arquero tapaba los nombres de los centrales. La línea de defensa sube 2,5 puntos y el espacio sale del hueco entre el medio y el ataque. El arquero, los delanteros y la mitad de la cancha no se mueven. La prueba `test_the_back_line_leaves_room_for_the_goalkeeper` lo cuida en todas las formaciones.
- `pitch.html` y `dashboard.css`, cancha. La nota arranca a la altura del borde del círculo, como en la maqueta, la ficha no pasa del 24 % del ancho, la nota de un jugador pegado a la banda derecha se asoma sobre el borde en lugar de cortarse, y el nombre del equipo de arriba se corta antes del arquero.
- `scoring.js`, puntuar. La página abría desplazada hacia abajo y escondía el nombre y la nota del jugador, porque el `#sec-1` se escribía mientras cargaba. Ahora la dirección cambia solo cuando la persona pasa de sección, las pestañas se pegan a la barra sin dejar franja y cada sección deja espacio para ellas al abrirla desde la dirección.
- `_player_card.html`, tarjeta. "solo 1 partido" reemplaza a "1 partido" en lugar de repetirlo, y ya no sale en los jugadores sin partidos.
- `dashboard.css`, separadores. El punto cierra el dato anterior, así que al partir el renglón queda al final ("16 años ·") y no al principio, y cada dato pasa entero al renglón siguiente.
- `overview.html`, Decisiones. Una entrada de la leyenda por color ("A firmar y Avanzar"), y el número del título es lo que suma la franja.
- `base.html` y `dashboard.css`, barra. Desde 1.024 px el logo y Salir van en los bordes del contenido, como en la maqueta, y el usuario sale solo con su inicial. El buscador aparece desde 1.280 px. El menú en línea arranca en 880 px y no en 720, porque entre 721 y 879 (un iPad vertical) la barra se salía de la pantalla y Salir no se veía.
- `overview.html`, la cuarta cifra queda sobre la columna de la derecha. `players.html`, los encabezados numéricos van a la derecha y todas las filas miden lo mismo.
- `player_detail.html`, el eje del gráfico de evolución va con coma y el Resumen IA va dentro de Seguimiento, como en la maqueta.
- `lineup.html` en el celular, cada fila es una rejilla con el puesto arriba y el dorsal y el nombre debajo, y el nombre pasa de 121 a 214 px a 360 de ancho.
- `charts.py` y `player_detail.html`, en el celular el gráfico de evolución se dibuja al ancho de la tarjeta (320) sin los nombres de las franjas, en lugar de salirse de ella con barra horizontal.
- Textos, "En vivo" también en el detalle del partido (decía "En curso"), SKIP en mayúsculas en el pie, y sin raya ni punto y coma en las ayudas.

Queda para decidir, sin cambio en esta rama.
- Las notas salen con dos decimales, uno o ninguno según el valor ("4,83", "1,5", "4"), y las maquetas muestran uno. Pasar a un decimal fijo cambia cómo se leen los empates y los bordes entre niveles, así que no se tocó.
- El resumen muestra todos los destacados (35 en la base de prueba) y la maqueta muestra seis con el total. Mostrar menos cambia lo que Central ve hoy.
