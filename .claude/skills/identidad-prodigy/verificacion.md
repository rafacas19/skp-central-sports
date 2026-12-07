# Verificación

Dos pruebas, y las dos tienen que pasar. El chequeo mide lo que se pinta. La comparación con las capturas juzga lo que el chequeo no ve (la proporción, el orden, el aire).

## 1. El chequeo sobre la página pintada

Con la app corriendo en local (`docker compose up --build`, en http://localhost:10000) y un usuario de prueba con permiso de escritura, se corre así.

```
pip install playwright && playwright install chromium        # una sola vez
python .claude/skills/identidad-prodigy/revisar_identidad.py --base http://localhost:10000 --usuario <usuario> --clave <clave>
```

- Arranca por las rutas de la navegación y sigue los enlaces del panel, hasta 40 páginas y dos de cada forma (dos jugadores, dos partidos). Solo abre enlaces. Nunca envía un formulario.
- Revisa cada página a 1.440 y a 390 px y deja las capturas en `docs/identidad-prodigy/capturas/1440/` y `.../390/`, más `revision.json` con todo lo que encontró.
- Sale con 1 si hay una falla, con 0 si solo hay avisos.
- Para una sola pantalla mientras trabajas, `--rutas /dashboard/partidos --sin-rastreo`.
- Las pantallas que necesitan un partido en vivo o un jugador evaluado se revisan solo si la base local los tiene. Si faltan, crea esos datos de prueba en la base local antes de correrlo.

Qué hacer con cada falla.
- `color`, `letra`, `familia`, `radio`. Cambia el valor por el token que corresponde. Nunca agregues el valor a `tokens.css` para que pase.
- `contraste`. Usa la pareja de colores que la ficha del componente indica. Si la pieza ya usa esa pareja y falla, anótalo en "Para Rafael".
- `style`. Pasa ese estilo a una clase de `dashboard.css`. Si el valor sale de los datos, pásalo como variable (`style="--w: 46%"`) y úsalo en la clase.
- `desborde`. Busca lo que se sale a 390 px (una tabla sin `.stack`, un ancho fijo, una palabra larga) y arréglalo en el CSS del celular.
- El aviso de `contraste` sobre un color de la escala es conocido (el texto pequeño sobre el rojo de A descartar da 3,91) y no se corrige, porque esos colores los aprobó el cliente.

## 2. La comparación con las capturas

Para cada pantalla, abre su captura nueva y la de referencia una al lado de la otra (`plantillas.md` dice contra cuál se compara cada una) y revisa en este orden.

1. Las mismas zonas en el mismo orden, con la misma proporción (cuántas columnas, qué va arriba, qué va a la derecha).
2. El mismo tratamiento de cada pieza (fondo, borde, radio, letra, peso) que su par en la referencia.
3. El color de la escala solo donde hay una nota o una decisión.
4. El aire entre bloques parecido al de la referencia. Nada pegado a un borde, nada flotando con un hueco que no tiene la referencia.
5. Los títulos del mismo nivel iguales a los de las otras pantallas.
6. A 390 px, nada cortado, nada encimado y los nombres de la cancha legibles.

Máximo tres vueltas por pantalla. Si a la tercera sigue sin parecerse, anota la diferencia en "Para Rafael" con las dos capturas y sigue con la siguiente.

Las capturas de referencia tienen datos de ejemplo (nombres, cifras, fechas). Se compara la forma, nunca los datos.
