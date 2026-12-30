<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-dia.svg">
  <img src="assets/hero-noche.svg" width="100%" alt="Agent Workshop Skills · Manual abierto bajo la luna">
</picture>

# Agent Workshop Skills

[English](README.md)

**Seis guías para que tu agente de programación te enseñe qué comprobó.**

Pídele que revise un cambio, inspeccione un script o guarde tu trabajo en Git. En esta comparación a ciegas, dos lectores simulados eligen la figura con más píxeles pintados. Ambos eligen B, el cuadrado.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/demo-dia.svg">
  <img src="assets/demo-noche.svg" width="100%" alt="Revisar una herramienta, guardar una instantánea de Git y comparar a ciegas">
</picture>

```text
reader=1 frame=0 full=B
reader=2 frame=0 full=B
```

## Qué incluye

| Guía | Cuándo usarla | Qué obtienes |
| --- | --- | --- |
| [blind-review](blind-review/SKILL.es.md) | Solo cambia una zona de la imagen | Recuento de píxeles y votos descifrados |
| [model-3d](model-3d/SKILL.es.md) | Vas a preparar el esqueleto de una malla | Comparación de siluetas y prueba de flexión |
| [preview-clip](preview-clip/SKILL.es.md) | Quieres comparar dos planos en el móvil | Vídeo vertical sin sonido |
| [inspect-skill](inspect-skill/SKILL.es.md) | Vas a instalar una guía de terceros | Lista de acciones que conviene revisar |
| [forge-skill](forge-skill/SKILL.es.md) | El equipo tropieza con el mismo error | Guía revisada en dos idiomas |
| [git-snapshot](git-snapshot/SKILL.es.md) | Necesitas guardar trabajo a medias | Rama local que conserva HEAD y el índice |

## Cómo instalar una guía

Lee las instrucciones y revisa los scripts. Copia la carpeta completa `blind-review` dentro del proyecto, en [.claude/skills/](https://code.claude.com/docs/en/skills) para Claude Code o en [.agents/skills/](https://developers.openai.com/codex/skills/) para Codex. En otros agentes usa su carpeta de guías o abre [SKILL.md](blind-review/SKILL.md) directamente. Conserva los scripts junto al archivo.

Abre una sesión en el proyecto y pide al agente que compare dos imágenes con `blind-review`. Si prefieres probar el ejemplo por tu cuenta, sigue estos pasos.

## Primeros pasos

Desde la raíz del proyecto, crea y activa un entorno local con Python 3.11.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS (bash, zsh)**

```sh
python3.11 -m venv .venv
source .venv/bin/activate
```

En la misma terminal, ejecuta

```sh
python -m pip install -r requirements.txt
python examples/demo.py trial
```

Usa una carpeta `trial` nueva. Busca `outside=0` en el resultado completo. Significa que no cambió ningún píxel fuera de la zona elegida. Las parejas idénticas deben empatar. Revisa [círculo](examples/circle.png), [cuadrado](examples/square.png) y [votos descifrados](examples/output.txt).

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-dia.svg">
  <img src="assets/divider-noche.svg" width="100%" alt="">
</picture>

## Cómo funciona

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/flow-dia.svg">
  <img src="assets/flow-noche.svg" width="100%" alt="Revisar una herramienta, guardar una instantánea de Git y comparar a ciegas">
</picture>

Conserva la clave en `trial/private`. Da a cada lector una sola carpeta de `trial/deliveries`. La vista entera y la ampliación son dos vistas de un mismo juicio. Ejecuta cada guía desde su carpeta. Consulta `--help` en cada script antes de elegir entradas.

## Límites y pruebas

La demo comprueba papeletas con votos sintéticos. El lector puede omitir conductas ocultas. Las mallas requieren Blender 4.3+. El vídeo usa FFmpeg y ffprobe 6+ con libx264 y drawbox. La prueba de vídeo se omite si faltan esas herramientas. Crear una instantánea exige Git 2.40+ y autorización para escribir una rama local. Su prueba simula Git.

```sh
python -B -m unittest -v
```

## Próximos pasos

Empieza con la comparación a ciegas. Repite con una respuesta ausente y confirma que se rechaza la papeleta.

## Licencia

[MIT](LICENSE) · BrierStudios · [Contribuir](CONTRIBUTING.md) · [Seguridad](SECURITY.md)
