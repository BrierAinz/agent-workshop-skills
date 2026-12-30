---
name: preview-clip
description: Usar al preparar una copia vertical muda o comparar dos planos de cadencia constante lado a lado.
---

# preview-clip

Ejecuta `python scripts/preview.py a.mp4 review.mp4 --b b.mp4 --start-b 0 --strip strip.png`. Omite B para un plano. Usa FFmpeg y ffprobe 6+ con libx264 y drawbox. Exige 9:16, cadencia constante igual y recuento de cuadros.

Usa destinos nuevos. Los clips de menos de tres segundos se repiten tres veces por defecto. Revisa cuadros, BT.709, H.264, faststart y tira. Aparta la copia si falla.

## Elegir el corte

Úsala para una copia breve de revisión. Conserva el máster para sonido, color y entrega. La copia sale sin audio ni capítulos. Si falta el recuento o la cadencia es variable, detente y consigue una fuente adecuada. Mantén el original intacto.

1. Inspecciona el primer flujo con `ffprobe -v error -select_streams v:0 -show_streams a.mp4`. Compara r_frame_rate, avg_frame_rate y nb_frames con B. El desplazamiento se cuenta desde cero. B debe cubrir todos los cuadros de A tras ese inicio.
2. Para un plano ejecuta `python scripts/preview.py a.mp4 solo.mp4 --repeat 1`. Para dos usa la orden anterior. A queda a la izquierda y B a la derecha. La repetición cuenta pasadas totales. Cero elige la regla automática.
3. Cada vista pasa por una cuadrícula de 270 × 480 y se amplía cuatro veces por vecino próximo. La tira muestra hasta seis cuadros iniciales consecutivos. Comprueba con ella sincronía y rótulos. Mira la copia en movimiento para juzgar el gesto completo.

## Ejercicio

Toma 24 cuadros a 12 fps y una alternativa de 30 cuadros desde el cuadro 6. Con `--start-b 6 --repeat 1` encaja justo. Espera 24 cuadros a 2160 × 1920 y una tira de 3240 × 480. Un inicio de 7 debe fallar. A sola produce por defecto 72 cuadros a 1080 × 1920.

Exige H.264, yuv420p, matriz, primarias y transferencia BT.709, cadencia original y moov antes de mdat. Si falla la verificación, aparta la copia y elige nombres nuevos. Los rótulos A/B delatan el orden. Prepara otra ronda para un juicio a ciegas.

## Origen

Un gesto corto terminaba antes de fijar la vista y la segunda toma tenía una entrada más larga. La repetición y un inicio explícito hicieron repetible la comparación. La prueba cubre estructura y tiempo, no la decisión artística.
