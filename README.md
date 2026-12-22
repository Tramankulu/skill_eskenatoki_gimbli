# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v1.2 para generar escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Demostración · Rue des Tilleuls v0.6

![Calle principal del modelo GLB de Rue des Tilleuls](docs/img/rue-des-tilleuls-v06-sur.jpg)

*Render en primera persona del GLB reimportado en Blender. No es una ilustración conceptual ni una captura del juego en ejecución.*

| Cocina transitable | Almacén transitable |
| --- | --- |
| ![Cocina con chimenea, alacena y alfombra](docs/img/rue-des-tilleuls-v06-cocina.jpg) | ![Almacén con alacena y cajas](docs/img/rue-des-tilleuls-v06-almacen.jpg) |

**Novedades de la skill v1.2:** interiores modulares, atlas de mobiliario, colisiones calculadas a partir de sus dimensiones, validación de accesos y detección de límites que invaden una habitación. Se puede reutilizar un directorio de recursos previo o un ZIP y conservar una configuración anterior.

### ¿Qué genera?

- Escenarios 3D originales con fachadas, cubiertas y vegetación de aspecto ilustrado a mano.
- Materiales pintados sin iluminación dinámica (unlit), sombras dibujadas y recortes de vegetación.
- Modelo visual GLB, malla de colisión, archivo JSON con puntos de inicio y rutas comprobadas.
- Proyecto editable de Blender y ejemplo de carga en Rust/Macroquad.
- Vistas reales del modelo exportado, separadas de las referencias conceptuales.

| Datos | v0.5 | v0.6 |
| --- | ---: | ---: |
| Edificios | 11 | 11 |
| Triángulos visuales | 11.418 | 12.240 |
| Texturas integradas | 32 | 40 |
| Cajas de colisión | 47 | 57 |
| Vistas renderizadas | 5 | 7 |
| Puntos de control comunicados | 4/4 | 6/6 |
| Interiores | 1 | 2 |

Consulta [la configuración](assets/scene.json) y [los módulos de interiores](references/interiors.md). Las pruebas de conectividad se realizan fuera del motor; Macroquad todavía no se ha ejecutado. 

<details>
<summary>Galería de la versión anterior v0.5</summary>

![Cruce](docs/img/rue-des-tilleuls-cruce.jpg)
![Pasaje](docs/img/rue-des-tilleuls-pasaje.jpg)

</details>

## Instalación en Claude Code

Desde el directorio de tu videojuego:

```bash
mkdir -p .claude/skills
git clone https://github.com/Tramankulu/skill_eskenatoki_gimbli.git .claude/skills/crear-escenarios-anime
```

Invoca `/crear-escenarios-anime` en Claude Code. Para otros asistentes que admitan Agent Skills, instala la carpeta completa con `SKILL.md`, `scripts`, `references` y `assets` siguiendo sus instrucciones.

## Generar la calle de ejemplo

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v0.6.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v0.6.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

También puedes preparar otro proyecto con `--assets-dir /ruta/escenario-existente` en lugar de `--archive`. Consulta `references/scene-config.md`, `references/art-direction.md` y `references/interiors.md`. La plantilla v0.6 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.
