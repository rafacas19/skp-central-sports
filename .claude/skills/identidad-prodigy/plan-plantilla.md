# Plan de la identidad Prodigy, Propuesta A

Se sigue en este orden y se marca cada casilla al terminarla. Cada pantalla se da por hecha cuando pasa las dos pruebas de `.claude/skills/identidad-prodigy/verificacion.md`.

## Fase 1. Preparación
- [ ] Leer `.claude/skills/identidad-prodigy/SKILL.md` y sus archivos, y mirar las cuatro capturas de `pantallas/`
- [ ] Crear una rama para el trabajo
- [ ] Copiar `fuentes/*.woff2` a `scouting_bot/dashboard/static/fonts/` y `logos/prodigy-negro.png` a `scouting_bot/dashboard/static/img/`
- [ ] Poner `tokens.css` al principio de `dashboard.css` y quitar `--green-*`, `--border`, `--text`, `--muted` y `--danger`
- [ ] Crear `rating_level` en `models.py` con el mismo cálculo de `decision_for_rating`, hacer que esta la use y registrar el filtro Jinja `nivel`
- [ ] Correr `pytest` y confirmar que sigue pasando

## Fase 2. Piloto con maqueta (contra su captura)
- [ ] `base.html`, barra de arriba, navegación y usuario
- [ ] `_icons.html`
- [ ] `_player_card.html`
- [ ] `overview.html`
- [ ] `player_detail.html`
- [ ] `_match_bar.html`
- [ ] `pitch.html` (la camiseta sale y entra el círculo)
- [ ] `evaluation.html` y `scoring.js`

## Fase 3. Piloto sin maqueta, uno de cada tipo
- [ ] `matches.html` con `_filters.html` (lista)
- [ ] `player_new.html` con `_player_form.html` (formulario)
- [ ] `login.html` (acceso)
- [ ] Correr el chequeo sobre las pantallas de las fases 2 y 3 y dejar sus capturas en `docs/identidad-prodigy/capturas/`
- [ ] DETENERSE. Avisar que el piloto está listo para la revisión de SKIP y esperar su visto bueno antes de la fase 4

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

- (vacío)
