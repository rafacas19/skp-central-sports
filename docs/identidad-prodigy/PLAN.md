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
- [ ] `players.html`
- [ ] `decisions.html`
- [ ] `squads.html`
- [ ] `squad_detail.html`
- [ ] `match_detail.html`
- [ ] `match_new.html`
- [ ] `lineup.html`
- [ ] `formation.html` y `kits.js`
- [ ] `substitution.html`
- [ ] `player_edit.html`
- [ ] `player_merge.html`
- [ ] `player_delete.html`
- [ ] `match_delete.html`
- [ ] `users.html`
- [ ] `password.html`
- [ ] `not_found.html` y `forbidden.html`
- [ ] `profile_report.html`, `profile_report_empty.html` y `profile_report_text.html` (sin tocar la hoja del informe)

## Fase 5. Verificación completa
- [ ] El chequeo sale con 0 en todas las rutas, a 1.440 y a 390
- [ ] Cada pantalla comparada con su referencia, máximo tres vueltas
- [ ] `dashboard.css` sin colores fuera de `:root` y sin las variables viejas
- [ ] `pytest` pasa
- [ ] La sección "Para Rafael" está completa

## Para Rafael

Lo que el agente no pudo resolver sin inventar. Una línea por punto, con la plantilla, qué pasó y qué se necesita.

Estado al 7-dic-2026: fases 1 a 3 hechas, a la espera del visto bueno de SKIP para la fase 4.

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
- Pantallas de la fase 4. Ya heredan la barra, los tokens y las piezas comunes (botones, tablas, formularios, etiquetas), pero no se revisaron una por una ni se pasaron por el chequeo.
