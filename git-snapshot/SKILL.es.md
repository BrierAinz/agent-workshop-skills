---
name: git-snapshot
description: Usar con autorización para guardar cambios pendientes en una rama local nueva y conservar el índice y HEAD.
---

# git-snapshot

Confirma acceso exclusivo y revisa `git status --short -uall`. Revisa aparte los ignorados y datos sensibles. Usa un repositorio de confianza con Git 2.40+ e identidad configurada. Pueden ejecutarse filtros de Git.

Desde esta skill ejecuta `python scripts/snapshot.py . --branch snapshot/check --max-mb 3` sustituyendo el punto por el repositorio. Escribe objetos y una rama local. Revisa las exclusiones por tamaño y detente ante posibles secretos. Comprueba `git show --stat snapshot/check`. El estado no detecta todos los cambios simultáneos.

## Antes de limpiar o entregar

Úsala antes de mover, fusionar, retirar un worktree o cambiar de escritor con autorización si solo hay cambios en disco. Para el trabajo propio terminado prefiere un commit revisado. Hace falta un HEAD previo. Detente si hay otro escritor, el repositorio no es de confianza o el estado es incierto.

1. Inspecciona rutas preparadas, pendientes y nuevas. Comprueba `git status --ignored --short` por si algo requiere manejo aparte. Revisa los submódulos por separado. Los ignorados sin seguimiento quedan fuera. El borrado de un archivo seguido entra en la instantánea.
2. Elige un nombre libre. Por defecto se usa snapshot/ con fecha y hora local. El tope inicial es 3 MiB por archivo cambiado. Los mayores conservan la versión de HEAD en la rama o quedan ausentes si son nuevos. El filtro se aplica después de preparar cambios. Git puede escribir objetos incluso de archivos excluidos.
3. Un índice temporal prepara el árbol. El script inspecciona las líneas añadidas antes de crear commit y rama. Puede omitir binarios y formatos sensibles desconocidos. Detente ante un aviso y revisa en local. Subir la rama requiere otra orden.
4. Verifica la rama y el mensaje de estado, entradas del índice y HEAD intactos. Si cambió el estado inspecciona ambas versiones antes de reintentar. Un diff vacío da «Nothing to save» y no crea un punto de recuperación.

## Ejercicio de recuperación

Supón que el repositorio paper boat contiene un esquema modificado, un boceto nuevo, una caché ignorada y una exportación de 9 MiB. Desde esta skill ejecuta

~~~sh
python scripts/snapshot.py "paper boat" --branch snapshot/draft
git -C "paper boat" diff --stat HEAD snapshot/draft
git -C "paper boat" show snapshot/draft:outline.md
~~~

Espera esquema y boceto, con aviso de tamaño para la exportación. Informa de cualquier copia única excluida antes de limpiar. Para recuperar texto en un archivo nuevo comprueba antes el destino y usa `git show snapshot/draft:outline.md` desde el repositorio. Para conservar bytes exactos usa una salida binaria segura. Evita sobrescribir el borrador activo.

La prueba de raíz `python -m unittest test_workshop.Workshop.test_snapshot` simula Git e incluye una adición rechazada. Comprueba la rama real por separado en un repositorio autorizado.

## Origen

Apareció trabajo pendiente justo antes de retirar un worktree. Un primer respaldo también capturó una exportación grande desechable. La rama separada da un punto de recuperación y el control de tamaño hace visibles las omisiones.
