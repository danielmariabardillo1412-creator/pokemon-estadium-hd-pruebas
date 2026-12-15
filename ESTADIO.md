# Estadio central, pieza independiente

Esta rama desarrolla únicamente el estadio. El contexto en el render general es una maqueta de pruebas, no la plaza local actual.

- Volumen reconstruido a partir del encuadre original: óvalo ancho, cuerpo redondeado, cúpula más estrecha, franja oscura y anillo de base.
- Acceso: nombre STADIUM en siete letras de relieve adaptadas a la curvatura, umbral y rellano y peldaños de piedra. El vestíbulo tiene puertas acristaladas, espacio detrás y luz indirecta. La entrada de servicio posterior es independiente.
- Detalle: ligeras diferencias de tono en piedra y metal, juntas del zócalo, lamas de ventilación y rejilla en el umbral. El .blend editable compartido en el chat añade cinco grupos de piezas y un anclaje para mover el estadio entero.
- Vestíbulo con seis paños finos de vidrio, marcos, revestimiento de piedra y bandas de luz indirecta. Encuentros laterales comprobados dentro del basamento; no es una entrada jugable.
- Cotejo de la captura 320×240: aproximadamente 90 píxeles de cuerpo blanco, 60 de cúpula, 57 de letras y 110 de anillo. La separación laboratorio–Game Boy ronda los 200 píxeles, así que el cuerpo ocupa aproximadamente el 45 % de ese intervalo en la captura. La fachada y la cubierta se comparan desde el frente; profundidad y parte posterior siguen siendo estimaciones. El ancho final respecto al laboratorio, la consola y las calles se revisará en el terreno local, no en la maqueta de pruebas.
- Cotejo de la cubierta en nueve alturas dentro del perfil dorado de la captura: error medio de anchura normalizada 17,7 → 6,7 puntos al reajustar tanto el perfil físico como el ángulo de revisión (aprox. 8,5°). No es un error 3D ni certifica posición o escala en el terreno.
- V14: fachada simplificada de 180 paneles a 46 paños grandes, junta radial fina y collar mineral corrido. Cúpula de amarillo más claro, sin alterar su curvatura. Rótulo de siete piezas separado del dintel, ancho proyectado 63,7 % del cuerpo. Revisado en Blender de frente y en oblicuo. Sigue pendiente el ajuste de posición a la cámara de la plaza real.
- V15: ajuste vertical sobre el acceso, sin variar huella, anchura, acceso ni curva de cubierta. Al comparar al mismo ancho, la distancia aparente desde el alero al pie pasa del 40 % al 47 % del ancho (referencia aproximadamente 51 %, con el pie parcialmente oculto). Revisado en Blender en frontal y oblicuo. Sigue pendiente cotejar escala y emplazamiento con los otros edificios en la plaza local.
- V16: los laterales vuelven hacia el pie con una interpolación de tangente continua. Se preservan el ancho máximo, la cubierta, la entrada y el anillo. La diferencia media de ancho en nueve filas de la silueta baja de 2,74 a 1,22 puntos (comparación frontal, mismo ancho; puntos de referencia aproximados). Revisado de frente y en diagonal en Blender.
- Anclaje conservado: X=-0,60; Y=2,50; pavimento base Z=0,025 (unidades de Blender).
- La entrega de Actions incluye `modelo/Estadio_Central_Independiente.blend`, biblioteca de colección: importar **02 Estadio central** desde Blender. Los planos de revisión se guardan en `vistas`.

No se modifica el terreno local, no se incorporan mapas, capturas ni texturas originales y no se integra en el juego. [Prueba del pase actual en Actions](https://github.com/danielmariabardillo1412-creator/pokemon-estadium-hd-pruebas/actions/runs/49493496936).
