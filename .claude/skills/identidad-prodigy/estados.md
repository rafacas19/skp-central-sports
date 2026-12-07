# Estados

La maqueta dibuja cada pantalla en un solo momento. Estos son los demás momentos, y valen para todas las pantallas. Ninguno usa un color de la escala de la nota.

## Puntero encima
- Botón principal. Fondo `--p-navy-hover`.
- Botón secundario. Fondo `--p-papel`.
- Botón de peligro. Fondo `--p-peligro` y texto `--p-blanco`.
- Tarjeta que es enlace (tarjeta de jugador, fila de partido). El borde pasa de `--p-linea` a `--p-borde`. Nada se mueve ni cambia de tamaño.
- Enlace de texto. Subrayado, en su mismo color.
- Opción de un selector (navegación, secciones). Texto `--p-navy`.
- En el celular no hay puntero, así que ninguna información depende de este estado.

## Foco visible
- Todo lo que se puede tocar con el teclado (enlaces, botones, campos, casillas, fichas de la cancha, opciones de selector) muestra `box-shadow: var(--p-foco)` con `:focus-visible`, un anillo blanco de 2 px y otro `--p-navy` de 2 px.
- Nunca `outline: none` sin poner el anillo en su lugar.

## Presionado
- Botones y fichas de la cancha bajan 1 px (`transform: translateY(1px)`) mientras se presionan.

## Deshabilitado
- Opacidad 0,5 y cursor `not-allowed`, con el mismo color de su tipo.
- Al lado o debajo, en `--p-t-min` `--p-texto-2`, lo que falta para habilitarlo ("Escoge un perfil para puntuar"). Un botón apagado sin decir por qué es un error.

## Vacío
- Cuando una lista no tiene nada, en el lugar de la lista va un panel blanco con una frase en `--p-t-base` `--p-texto-2` que dice qué va a aparecer ahí y cómo llega, y el botón principal a la acción si la persona puede hacerla ("Todavía no hay partidos registrados" con "+ Nuevo partido").
- Se conservan las frases que la app ya tiene, con este estilo.

## Cargando y guardando
- `scoring.js` guarda solo. Mientras guarda, la barra de abajo dice "Guardando…" en `--p-t-sec` `--p-texto-2`, y al terminar "✓ Guardado".
- Lo que tarda en cargar se queda en su lugar con su espacio reservado, para que la página no salte.

## Mensajes de la app
- Guardado o actualizado (`.saved-note`). Panel con fondo `--p-nota-ia`, radio `--p-r-md`, relleno `--p-e3` `--p-e4`, un "✓" en `--p-navy` y el texto en `--p-t-base` `--p-texto`.
- Error de un campo (`.field-error`). El borde del campo pasa a `--p-peligro` y debajo el mensaje en `--p-t-sec` `--p-peligro` con un ícono de alerta antes del texto.
- Error al cargar o guardar algo. En el lugar de la pieza que falló, un panel blanco con borde 1 px `--p-peligro`, el mensaje en `--p-t-base` `--p-texto` y un enlace para volver a intentar.
- Aviso de solo lectura (`.readonly-note`). Texto `--p-t-sec` `--p-texto-2` sobre el fondo, sin panel.
- Una confirmación de borrado (`match_delete.html`, `player_delete.html`) es una tarjeta blanca con el título de pantalla, qué se va a borrar en `--p-t-base`, y los botones Borrar (peligro lleno) y Cancelar (secundario).

## Páginas de error (`not_found.html`, `forbidden.html`)
- El encabezado de pantalla con su título y, debajo, una frase en `--p-texto-2` y un botón secundario para volver al resumen.
