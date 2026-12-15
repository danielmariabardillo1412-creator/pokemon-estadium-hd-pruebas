# Plaza inicial: prototipo 3D

Primer modelo editable de una isla de selección de modos. Conserva la lectura del original: estadio de cúpula amarilla en el centro, laboratorio con observatorio a la izquierda, consola sobre una terraza y viaducto a la derecha, minijuegos delante, y los edificios secundarios alrededor. El modelo y los materiales se crearon desde cero. No incluye ROM, texturas del juego, capturas originales, guardados ni archivos del mod.

- **Abrir en Blender:** `modelo/Plaza_Inicial.blend`.
- **Vista panorámica:** `vistas/Plaza_Inicial.png`.
- **Rehacer desde el script**, en un directorio de salida aparte:
  `blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python scripts/construir_plaza.py -- salida`
- **GitHub Actions:** el flujo «Blender de la plaza inicial» reconstruye la escena y deja un archivo editable y el render como artefacto. No necesita acceso a un PC personal ni a archivos locales.

Es un prototipo visual. Sus caminos y edificios exteriores son mallas, pero no se han probado colisiones con un personaje ni se ha integrado en el juego.
