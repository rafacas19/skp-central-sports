---
name: identidad-prodigy
description: Identidad visual Prodigy Players (Propuesta A) del panel de scouting de Central Sports. Úsala siempre que vayas a tocar una plantilla de scouting_bot/dashboard/templates, dashboard.css o un JS de static, cuando crees o cambies una pantalla, y cuando te pidan aplicar, revisar o corregir el diseño. Trae los tokens, la ficha de cada componente, la pieza que usa cada plantilla, los estados, el plan de trabajo y un chequeo que reprueba lo que se sale de la identidad.
---

# Identidad Prodigy Players, Propuesta A

El panel de scouting (`scouting_bot/dashboard/`, FastAPI con plantillas Jinja y un solo `dashboard.css`) pasa de su verde de hoy a la identidad que Central Sports aprobó el 4 de diciembre de 2026, la Propuesta A. Esta skill trae todo lo necesario para aplicarla en todas las pantallas, igual en todas. Lo que no está aquí no existe para este trabajo.

## Qué se aprobó

Mira primero las cuatro pantallas de `pantallas/`. Son las que vio y escogió el cliente.
- `1 Resumen.png` es `overview.html`.
- `2 Ficha del jugador.png` es `player_detail.html`.
- `3 Cancha en vivo (celular).png` es `pitch.html`.
- `4 Puntuar al jugador (celular).png` es `evaluation.html`.

Fondo papel claro, tarjetas blancas de borde fino, azul Prodigy en la estructura, Anton en títulos y cifras, Poppins en el texto, barra de arriba blanca con el logo negro de Prodigy, y cada jugador con el color de su nota en una escala de cinco niveles (del azul de A firmar al rojo de A descartar). En la cancha cada jugador es un círculo, sin camisetas.

Las capturas mandan en la forma (qué piezas hay, dónde van, su proporción). Los valores exactos mandan desde `tokens.css` y `componentes.md`, que corrigen algunos de la maqueta. El gris secundario pasa a #5E6A72, la etiqueta En vivo y los errores van en el rojo oscuro #B3261E, los tamaños de letra con medio punto se redondean a la escala y los nombres de la cancha suben a 13 px. Los nombres, las cifras y las fechas de las capturas son de ejemplo.

## Las reglas que no se rompen

1. **Solo los tokens.** Todo color, tamaño de letra, espacio, radio y sombra sale de `tokens.css`. Un valor escrito a mano en el CSS o en una plantilla es un error, aunque se parezca a uno de la lista.
2. **El color de la escala va solo con una nota o una decisión.** Los cinco colores `--p-n1` a `--p-n5` aparecen junto a una nota o a una decisión, y en ningún otro caso. Un partido en vivo, un rol de usuario, un error o un mensaje de guardado usan otros colores (`estados.md`).
3. **El nivel sale de la app.** El nivel de una nota es el mismo cálculo de `models.decision_for_rating`, sin cambiarlo. Crea en `models.py` una función `rating_level(rating)` que devuelva el entero de 1 a 5 con ese mismo cálculo, haz que `decision_for_rating` la use, y regístrala como filtro Jinja `nivel`. En las plantillas la clase es `n{{ rating | nivel }}`.
4. **Un nivel de título, un estilo.** Título de pantalla en Anton, en mayúscula y en azul Prodigy (`--p-t-pantalla`, y `--p-t-pantalla-cel` bajo 720 px). Título de tarjeta o panel en Poppins 600 de 15 px en azul Prodigy. Todos los del mismo nivel son iguales en todas las pantallas.
5. **Solo piezas del repertorio.** Cada plantilla usa las piezas de `componentes.md` que le asigna `plantillas.md`. Si una pantalla necesita una pieza que no está, no la inventes. Anótala en la sección "Para Rafael" de `docs/identidad-prodigy/PLAN.md` y sigue con lo demás.
6. **Se cambia la apariencia, no lo que la app hace.** Antes de construir una pieza de la maqueta, comprueba en el código que la app ya tiene ese dato o esa ruta (por ejemplo, el buscador de la barra o el promedio por sección). Si lo tiene, constrúyela con ese dato. Si no lo tiene, anótala en "Para Rafael" y deja esa parte como está hoy.
7. **Coma decimal y sin cifras inventadas.** Las notas se ven con coma (4,6), con el filtro `valoracion` que ya existe. Ningún dato de ejemplo de las capturas entra a la app.
8. **Sin estilos en línea.** Cero atributos `style` en las plantillas, salvo las variables que salen de los datos (`--x`, `--y`, `--w`, `--shirt` e `--ink` de los equipos, que ya pone `kits.py`).
9. **Celular primero en lo que se usa en la cancha.** `pitch.html`, `evaluation.html`, `lineup.html`, `formation.html` y `substitution.html` se usan en la tribuna con el celular. A 390 px nada se corta ni se sale de su columna, y los nombres de la cancha van a 13 px como mínimo.
10. **El informe de perfil en PDF no se toca.** `_profile_report_sheet.html`, `profile_report_print.html` y `profile_report.css` conservan el formato que Central ya usa. En `profile_report.html`, `profile_report_empty.html` y `profile_report_text.html` cambia solo lo que heredan de `base.html` y sus botones.

## Cómo se trabaja

Sigue `docs/identidad-prodigy/PLAN.md` en su orden y marca cada casilla al terminarla. Si el archivo no existe en el repositorio, cópialo desde `plan-plantilla.md` de esta carpeta.

1. **Preparación.** Lee esta skill entera, mira las cuatro capturas, copia `fuentes/*.woff2` a `scouting_bot/dashboard/static/fonts/` y `logos/prodigy-negro.png` a `scouting_bot/dashboard/static/img/`, y pon `tokens.css` al principio de `dashboard.css`.
2. **Piloto con maqueta.** `base.html`, la tarjeta de jugador y las cuatro pantallas aprobadas. Cada una se compara contra su captura (`verificacion.md`).
3. **Piloto sin maqueta.** Una pantalla de cada tipo, `matches.html` (lista), el formulario de jugador (`_player_form.html` en `player_new.html`) y `login.html`. Al terminar esta fase, detente. Deja las capturas en `docs/identidad-prodigy/capturas/` y avisa que el piloto está listo para que SKIP lo revise. No sigas hasta que te lo digan.
4. **El resto.** Las demás plantillas, cada una copiando el estilo de la pantalla piloto de su tipo.
5. **Verificación completa.** `revisar_identidad.py` sin fallas en todas las rutas, a 1.440 y a 390.

## Cuándo está terminado

- `python .claude/skills/identidad-prodigy/revisar_identidad.py` sale con 0 en todas las rutas, en los dos anchos.
- Cada pantalla con maqueta se parece a su captura, y cada una sin maqueta se parece a la piloto de su tipo, comparadas a ojo como dice `verificacion.md`, con un máximo de tres vueltas por pantalla.
- No quedan en `dashboard.css` las variables `--green-*`, `--border`, `--text`, `--muted` ni `--danger`, ni un color escrito fuera de `:root`.
- Las pruebas del repositorio (`pytest`) siguen pasando.
- La sección "Para Rafael" del plan dice todo lo que quedó por decidir.

## Los archivos de esta carpeta

| Archivo | Para qué |
|---|---|
| `tokens.css` | Todas las variables de la identidad, con su uso |
| `componentes.md` | Cada pieza con su anatomía, medidas, estados y dónde va en la app |
| `estados.md` | Puntero encima, foco, presionado, deshabilitado, vacío, cargando, error y guardado |
| `plantillas.md` | Las 35 plantillas, qué piezas usa cada una y su pantalla de referencia |
| `verificacion.md` | Cómo correr el chequeo y cómo comparar con las capturas |
| `revisar_identidad.py` | El chequeo sobre la página pintada |
| `plan-plantilla.md` | El plan de trabajo, para copiar a `docs/identidad-prodigy/PLAN.md` |
| `pantallas/` | Las cuatro pantallas aprobadas, a escala 2 |
| `fuentes/`, `logos/` | Anton, Poppins y el logo de Prodigy |
