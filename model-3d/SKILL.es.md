---
name: model-3d
description: Usar al ajustar una malla a varias vistas o comprobar la topología y el volumen al doblar una articulación.
---

# model-3d

Iguala la escala de frente, perfil, espalda y tres cuartos. Marca las zonas supuestas. Guarda una base antes de doblar.

Ejecuta `python scripts/silhouette.py ref.png model.png --output diff.png`. Compara primero la referencia consigo misma. Debe dar 1.000. Las celdas positivas indican exceso y las negativas falta. Usa `--no-fit` para mantener el encuadre.

Con Blender 4.3+ ejecuta `blender -b --factory-startup --python-exit-code 3 --python scripts/audit_mesh.py -- --selftest`. Sustituye `--selftest` por `model.blend --bend elbow=110`. Comprueba las aristas abiertas, que aparezca el hueso y que conserve al menos el 85 % del volumen. Revisa el contacto cuadro a cuadro.

## Construir una pieza comprobable

Úsala para personajes deformables o referencias de pose. Omite objetos rígidos e iconos planos. Conserva por separado geometría, proyección y pintura para poder corregir un pulgar sin rehacer el esqueleto.

1. Reúne referencias de material, anatomía y topología de la pieza. Alinea las vistas en T y marca las que hayas tenido que deducir.
2. Trabaja cabeza, pelo, ojos y pestañas. Continúa por manos, brazos, piernas, pies, ropa, texturas y esqueleto. Guarda una silueta por vista y compara con la misma cámara antes y después de cada cambio grande.
3. Lee la rejilla en porcentaje de la altura de referencia. El rojo señala superficie proyectada sobrante. Antes de quitar volumen comprueba la profundidad desde otro ángulo.

| Zona | Construcción |
|---|---|
| Boca y ojos | Anillos concéntricos. Lleva los labios hacia nariz y barbilla. |
| Rodillas, codos y dedos | De tres a cinco anillos perpendiculares al hueso. Da espacio al exterior del nudillo. Evita espirales. |
| Mano | Tiras del dorso a cada dedo y anillo en la base del pulgar. |
| Ojos | Blanco hundido, iris y pestañas separados para estilizar. Globo ocular para movimiento realista. |
| Pelo y ropa | Mechones curvos sobre casquete. Ropa cerrada con pliegues y grosor de borde. |

## Doblar antes de unir

Audita cada pieza y el conjunto. Abre solo archivos de confianza. La autoprueba dobla brazos sintéticos y compara un codo con anillos y otro con pocos cortes. Exige SELFTEST OK. El giro usa X local. Para una lámina abierta añade `--open Fringe`. Comprueba cuadriláteros antes de triangular. Si el hueso falta se puede omitir el giro, así que busca su volumen incluso tras PASS.

Iguala el número de vértices de las costuras. Enseña malla y sombreado de frente, perfil y tres cuartos a un lector independiente. Prueba brazos arriba, pose sentada, puño, parpadeo y boca abierta en primer plano. Tras tres fallos iguales divide la pieza, cambia de referencia o mide la profundidad.

## Ejercicio de agarre

Lista contactos y cuadros previstos. Mide inicio, mitad, extremos, impacto, vuelo y salida. En gestos breves revisa todos los cuadros. Anota cuadro, pareja, distancia firmada, escala, orientación y movimiento relativo. Resta el desplazamiento del soporte en coordenadas de mundo antes de revisar los píxeles.

En un dibujo de práctica una yema penetra 0,01 unidades en una vara y la palma mide una unidad. Es −1 %. Un margen de −3 % a +0,5 % acepta ese dedo. Un pulgar a +12 % podría apoyarse en el índice. Mide esa pareja aparte. Adapta las tolerancias para pies y tela. La distancia por sí sola no demuestra fuerza.

Gira la cámara hasta separar pulgar e índice. Pinta tres tonos de piel, pliegue por nudillo, uña y luz de escena. Cuenta los píxeles visibles de uña tras el último solape. Si desaparece un cuadro revisa grosor, capas y ángulo. Mira tamaño final y ampliación. Conserva textura y reflejos. Compara en ambos órdenes con igual color, dos lectores independientes y controles. Si cambió el encuadre, repite con vistas iguales. Conserva aparte el arte aprobado.

## Origen

Un agarre medido aún parecía abierto porque dos dedos se fundían en la proyección. La silueta final reveló el fallo. El brazo sintético prueba una articulación y no certifica un personaje completo.
