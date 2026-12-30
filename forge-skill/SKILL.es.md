---
name: forge-skill
description: Usar tras un error costoso o repetido cuando un procedimiento breve y reutilizable pueda evitarlo.
---

# forge-skill

Reproduce el fallo y fija el resultado esperado. Busca primero una skill existente. Exige situación repetible, consecuencia importante y pasos comprobables.

Escribe el disparador, límites, ejemplo, salida ante fallo y origen en ambos idiomas. Desde aquí ejecuta `python scripts/validate.py ../blind-review`. Prueba un caso válido, uno parecido que deba quedar fuera y el fallo original en un contexto nuevo. Anota los pasos que aún dependan de la memoria.

## Decidir dónde va el arreglo

Cierra primero el incidente. Verifica el arreglo y separa causa probada de hipótesis. Después haz tres preguntas.

1. ¿Se arriesgó trabajo, se dio por bueno un resultado falso, se gastó tiempo importante o se repitió el fallo tras corregirlo?
2. ¿Puedes nombrar la situación que precederá a la próxima aparición?
3. ¿La prevención depende de una secuencia de acciones que alguien debe recordar?

Si alguna respuesta es negativa elige algo más sencillo. Guarda las preferencias como comentarios del proyecto. Impón por código las reglas deterministas y añade una prueba de regresión. Deja pasar una errata inocua. Si otra skill cubre la situación, mejórala antes de añadir un disparador.

## Escribir un procedimiento completo

Elige una carpeta y un nombre igual en minúsculas con guiones. Usa SKILL.md y SKILL.es.md. La descripción debe bastar por sí sola antes del fallo. Explica cuándo se aplica y dónde se detiene. Usa de 80 a 1024 caracteres en una línea y hasta 100 líneas por cuerpo.

Incluye pasos en orden, orden que funcionó, observaciones esperadas, condición de parada y origen breve con fecha y coste si se conocen. Extrae los pasos delicados o repetidos a scripts. Excluye datos personales e instrucciones ajenas. Una skill no concede permisos para publicar, gastar, borrar ni saltar protecciones. Deja intactas la configuración global y las skills ajenas.

## Ejercicio

Supón que dos lectores eligen repetidamente el vídeo con menos compresión. La sincronía ya está corregida. Añade una prueba de cambios fuera de la caja y conserva las decisiones humanas en la guía de comparación, incluida la separación de la clave. «Usar antes de comparar una edición local en planos iguales» indica cuándo actuar. «Mejorar la imagen» no da esa pista.

Valida una copia desechable. Cambia el campo name y espera una discrepancia. Restáuralo, retira un script citado y espera un aviso de archivo ausente. Repite el ejemplo real y el caso fallido. Desde la raíz usa `python -m unittest test_workshop.Workshop.test_skills`. El validador revisa estructura y ciertos patrones sensibles. El criterio exige lectura humana.

Comunica nombre, fallo que evita, pruebas y pasos sin comprobar. Deja la adopción y retirada al titular.

## Origen

Un fallo se repitió porque el recordatorio llegaba después del paso arriesgado. Adelantar el disparador y reproducir el fallo permite comprobar la lección.
