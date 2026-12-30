---
name: blind-review
description: Usar cuando dos imágenes o clips cambian en una zona y se necesite una comparación independiente a ciegas.
---

# blind-review

Fija una caja inclusiva y usa fuentes de la misma etapa. Ejecuta `python scripts/review.py prepare a.png b.png key batches --box 26 16 73 63`. En clips de cadencia constante indica `--start` para B y `--count` para la duración en cuadros. Si hay cambios fuera de la caja, revisa tiempo y color.

Separa la clave y descarta pistas visuales. Da una carpeta anónima a cada lector. Cuando ambos completen votes.json ejecuta `python scripts/review.py decode key batches`. Sustituye las lecturas incompletas. Separa empates y contradicciones por orden. El detalle y la vista entera pertenecen al mismo lector.

## Organizar una ronda controlada

Usa el mismo encuadre y dos personas ajenas a ambas versiones. Fija una pregunta antes de preparar los archivos, por ejemplo «¿Qué contorno se reconoce como forma cerrada a tamaño normal?». Cambiar la escena o la cámara invalida esa pregunta.

1. A empieza en cero. Cuenta también desde cero el inicio de B. Para vídeo usa FFmpeg y ffprobe 6+ con cadencias constantes iguales. B se ajusta a A por vecino próximo y se decodifica en BT.709. En PNG conserva los valores iniciales. Las coordenadas son izquierda, arriba, derecha y abajo en A. No amplíes la caja para ocultar una diferencia.
2. Comprueba todos los cuadros solicitados antes de muestrear. Hasta tres cuadros con cambios aportan vista entera y detalle ×4 en ambos órdenes. Dos controles de imágenes iguales se repiten dos veces cada uno. La clave conserva cuadros y órdenes.
3. Entrega solo una carpeta aleatoria a cada lector. Oculta nombres, clave, fechas, hipótesis y voto ajeno. Pide left, right o tie en cada franja y una explicación aparte de qué se entiende mejor. Conserva los nombres de archivo.
4. Descifra al recibir ambas papeletas. Una omisión o un control fallido invalida al lector. Repite con otra persona y carpetas nuevas. Si la preferencia cambia con el orden, registra conflicto. Informa por lector. Exige dos vistos buenos coherentes antes de recomendar un cambio. Publicar requiere otra decisión.

## Ensayo

En la raíz ejecuta `python examples/demo.py trial` con una ruta nueva. Círculo y cuadrado comparten límites. Espera 500 píxeles cambiados, cero fuera y ocho franjas por lector. Ambos lectores simulados cuentan píxeles pintados, eligen B y empatan en imágenes iguales. Solo quien coordina abre trial/private/key.json. Quita una respuesta y ejecuta `python blind-review/scripts/review.py decode trial/private trial/deliveries`. Debe rechazarla.

## Origen

En una comparación de luz el ruido de compresión delató una versión antes de mirar el cambio. Otra pista fue guardar la clave junto a las franjas. Igualar el procesado y separar las entregas elimina esas pistas. El ensayo comprueba el procedimiento y no predice gustos.
