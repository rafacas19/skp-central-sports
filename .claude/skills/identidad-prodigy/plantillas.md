# Las plantillas, una por una

Todas las de `scouting_bot/dashboard/templates/`. La columna "Se compara contra" dice con qué se juzga la pantalla al terminarla. Una captura de `pantallas/` si tiene maqueta, o la pantalla piloto de su tipo si no la tiene. Las piezas son las de `componentes.md`.

## Base y piezas compartidas

| Plantilla | Qué es | Piezas | Fase |
|---|---|---|---|
| `base.html` | El marco de todas las páginas | Página, Barra de arriba, Navegación, Usuario | 2 |
| `_icons.html` | Los íconos | Íconos en `currentColor` | 2 |
| `_player_card.html` | La tarjeta de jugador que usan varias pantallas | Tarjeta de jugador, Recuadro de nota, Medidor, Decisión, Tendencia | 2 |
| `_match_bar.html` | La barra del partido en el celular | Barra del partido, Etiqueta En vivo | 2 |
| `_filters.html` | Los filtros de las listas | Filtros, Formularios, Etiqueta pequeña | 3 |
| `_player_form.html` | El formulario de jugador | Formularios, Tarjeta o panel | 3 |

## Con maqueta (fase 2, se comparan contra su captura)

| Plantilla | Qué es | Piezas | Se compara contra |
|---|---|---|---|
| `overview.html` | Resumen, jugadores destacados | Encabezado de pantalla, Cifras, Franja de decisiones, Tarjeta de jugador, Caja En vivo, Lista de partidos | `pantallas/1 Resumen.png` |
| `player_detail.html` | Ficha del jugador | Cabecera de la ficha, Evolución por partido, Promedio por sección, Datos, Seguimiento, Resumen IA, Observaciones, Tablas | `pantallas/2 Ficha del jugador.png` |
| `pitch.html` | Cancha en vivo | Barra del partido, Campo, Ficha en la cancha, Escala completa, Suplentes, Botones | `pantallas/3 Cancha en vivo (celular).png` |
| `evaluation.html` | Puntuar a un jugador | Barra del partido, Cabecera del jugador, Secciones del perfil, Botones de puntuar, Barra de acciones, Formularios (identificar) | `pantallas/4 Puntuar al jugador (celular).png` |

En la ficha, `match_detail.html` y las demás, las piezas que la maqueta no dibuja (observaciones, formularios plegables, selecciones del jugador) van con su ficha de `componentes.md`.

## Piloto sin maqueta (fase 3, después se detiene para la revisión de SKIP)

| Plantilla | Tipo | Piezas |
|---|---|---|
| `matches.html` | Lista | Encabezado de pantalla, Filtros, Lista de partidos o Tablas, Etiqueta En vivo, Vacío |
| `player_new.html` con `_player_form.html` | Formulario | Encabezado de pantalla, Formularios, Botones |
| `login.html` | Acceso | Acceso, Formularios, Mensajes de la app |

## El resto (fase 4, se comparan contra la piloto de su tipo)

| Plantilla | Qué es | Piezas | Se compara contra |
|---|---|---|---|
| `players.html` | Lista de jugadores | Encabezado, Filtros, Tablas con Recuadro de nota pequeño y Decisión, Selección en tablas | `matches.html` |
| `decisions.html` | Jugadores por decisión | Encabezado, Filtros, título de cada grupo con la Decisión y su conteo, Tarjeta de jugador | `overview.html` |
| `squads.html` | Lista de selecciones | Encabezado, Tablas, Formularios en línea | `matches.html` |
| `squad_detail.html` | Una selección | Encabezado, Tablas con Recuadro de nota pequeño, Botón pequeño | `matches.html` |
| `match_detail.html` | Un partido | Encabezado, Datos, Etiqueta En vivo, Tablas, Observaciones | `player_detail.html` |
| `match_new.html` | Crear o editar un partido | Pasos de un asistente, Formularios | `player_new.html` |
| `lineup.html` | Dorsales y nombres | Pasos de un asistente, Tablas, Formularios | `player_new.html` |
| `formation.html` | Cómo forma cada equipo | Pasos de un asistente, Mini cancha, Formularios (color del equipo), Aviso | `pitch.html` |
| `substitution.html` | Hacer un cambio | Barra del partido, Formularios, Botones de puntuar | `evaluation.html` |
| `player_edit.html` | Editar jugador | Formularios | `player_new.html` |
| `player_merge.html` | Fusionar perfiles | Aviso, Datos, Formularios, Botón de peligro | `player_new.html` |
| `player_delete.html` | Confirmar que se borra | Confirmación de borrado (`estados.md`) | `player_new.html` |
| `match_delete.html` | Confirmar que se borra | Confirmación de borrado | `player_new.html` |
| `users.html` | Usuarios | Encabezado, Tablas, Formularios, Botón pequeño, Etiqueta pequeña | `matches.html` |
| `password.html` | Cambiar contraseña | Formularios, Mensajes de la app | `login.html` |
| `not_found.html`, `forbidden.html` | Errores | Páginas de error (`estados.md`) | `login.html` |
| `profile_report.html`, `profile_report_empty.html` | Pantalla del informe de perfil | Encabezado, Botones, Aviso. La hoja del informe no se toca | `player_new.html` |
| `profile_report_text.html` | Texto del informe para copiar | Encabezado, Formularios, Botones | `player_new.html` |

## No se tocan

| Archivo | Por qué |
|---|---|
| `_profile_report_sheet.html`, `profile_report_print.html`, `static/profile_report.css` | Es el informe en PDF con el formato que Central ya usa |

## Los JS de `static/`
- `scoring.js`. Que cambie clases (`.on`, `.n1` a `.n5`) y nunca escriba colores. Los textos "Guardando…" y "✓ Guardado" de `estados.md`.
- `kits.js`. Sigue poniendo `--shirt` en la mini cancha mientras se escoge el color.
- `menu.js`. Sin cambios.
