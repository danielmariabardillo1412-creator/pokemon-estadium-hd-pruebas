# Plaza inicial: prototipo 3D

Primer modelo editable de una isla de selección de modos. Conserva la lectura del original: estadio de cúpula amarilla en el centro, laboratorio con observatorio a la izquierda, consola sobre una terraza y viaducto a la derecha, minijuegos delante, y los edificios secundarios alrededor. El modelo y los materiales se crearon desde cero. No incluye ROM, texturas del juego, capturas originales, guardados ni archivos del mod.

- **Abrir en Blender:** `modelo/Plaza_Inicial.blend`.
- **Vista panorámica:** `vistas/Plaza_Inicial.png`.
- **Rehacer desde el script**, en un directorio de salida aparte:
  `blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python scripts/construir_plaza.py -- salida`
- **GitHub Actions:** el flujo «Blender de la plaza inicial» reconstruye la escena y deja un archivo editable y el render como artefacto. No necesita acceso a un PC personal ni a archivos locales.

Es un prototipo visual. Sus caminos y edificios exteriores son mallas, pero no se han probado colisiones con un personaje ni se ha integrado en el juego.

## V02: completar la silueta y los recorridos

Se añadieron el malecón y el mirador oeste, la cancha ochavada con taludes, siete arcos abiertos bajo el viaducto y una sierra de fondo. Los elementos y las rutas se comparan primero con el fondo de referencia: aún faltan ajustes de escala, relieve, texturas y una prueba de navegación. La captura original y el documento de cotejo por capas se mantienen fuera del repositorio.

## V03: recuperar el campo de entrenamiento

La pradera vuelve a tener talud de tierra y un círculo color crema, sin líneas de fútbol ni bancos. Se usó el contorno medido en la imagen original. Se revisó además el palacio ribereño, el risco oscuro del fondo y el acceso del laboratorio. El puente, sus arcos y la torre de la consola se conservaron: el script compara su huella de geometría y posición antes y después del pase. El original y el cotejo por capas no se incluyen en el repositorio.
