# Instalación

1. Descomprime el ZIP y respalda tu README anterior.
2. Abre https://github.com/trololingo/trololingo (repositorio público de perfil, mismo nombre de usuario).
3. Sube `README.md` y `assets/` manteniendo exactamente sus rutas. Puedes subir `scripts/` si quieres conservar el generador.
4. Haz commit y visita tu perfil. Comprueba el resultado en móvil y en ambos temas.

Los GIF se reproducen como imágenes, no requieren JavaScript, workflows ni servicios externos. Cada GIF tiene una versión PNG para sustituirlo si prefieres una versión sin movimiento. Las visualizaciones son ilustrativas; no representan telemetría real. Confirma experiencia y formación antes de publicar.

Para regenerar los recursos: instala Python y Pillow (`pip install Pillow`), luego ejecuta `python scripts/build_assets.py`. En Linux se utilizan las fuentes Inter cuando están disponibles y DejaVu como alternativa; no se incluyen archivos de fuentes.
