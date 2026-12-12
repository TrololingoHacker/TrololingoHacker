# Publicar el perfil en GitHub

1. Descomprime el paquete y abre [`trololingo/trololingo`](https://github.com/trololingo/trololingo).
2. Pon `README.md` en la raíz del repositorio. Sube la carpeta `assets/` con sus rutas originales. Conserva `scripts/` si quieres volver a generar los gráficos.
3. Guarda los archivos en la rama predeterminada. Abre [tu perfil](https://github.com/trololingo) para revisar el resultado. GitHub muestra el `README.md` raíz del repositorio público cuyo nombre coincide con el de tu cuenta. [Documentación de GitHub](https://docs.github.com/es/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)

## Foto de perfil y animaciones

El retrato está integrado en la cabecera. También puedes subir [`assets/avatar.png`](./assets/avatar.png) como foto de perfil desde [los ajustes de GitHub](https://github.com/settings/profile). Si prefieres mostrar un gráfico sin movimiento, cambia su extensión de `.gif` a `.png` en el README.

El contador de visitas conserva el servicio de tu perfil original. Los seis iconos técnicos se cargan desde Skill Icons y los gráficos animados se cargan desde la carpeta `assets/`.

## Regenerar los gráficos

Con Python instalado, ejecuta estos comandos desde la raíz del repositorio. Conserva `assets/cover-portrait.jpg` como imagen base de la cabecera.

```console
python -m pip install -r scripts/requirements.txt
python scripts/build_assets.py
```
