# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v1.1 para generar escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Demostración · Rue des Tilleuls v0.5

![Calle principal del modelo GLB de Rue des Tilleuls, con fachadas ilustradas y vegetación por capas](docs/img/rue-des-tilleuls-calle.jpg)

*Render en primera persona del modelo GLB reimportado en Blender. No es una ilustración conceptual ni una captura del juego en ejecución.*

| Vista del cruce | Pasaje lateral |
| --- | --- |
| ![Cruce en sentido contrario](docs/img/rue-des-tilleuls-cruce.jpg) | ![Pasaje lateral con revoco pintado](docs/img/rue-des-tilleuls-pasaje.jpg) |

![Vista desde el interior de una habitación accesible](docs/img/rue-des-tilleuls-interior.jpg)

*Interior accesible desde la calle, con una puerta abierta en la geometría y colisiones separadas.*

### ¿Qué genera?

- Escenarios 3D originales con fachadas, cubiertas y vegetación de aspecto ilustrado a mano.
- Materiales pintados sin iluminación dinámica (unlit), sombras dibujadas y recortes de vegetación.
- Modelo visual GLB, malla de colisión, archivo JSON con puntos de inicio y rutas comprobadas.
- Proyecto editable de Blender y ejemplo de carga en Rust/Macroquad.
- Vistas reales del modelo exportado, separadas de las referencias conceptuales.

| Datos de la demostración v0.5 | Valor |
| --- | ---: |
| Edificios | 11 |
| Triángulos visuales | 11.418 |
| Texturas integradas | 32 |
| Cajas de colisión | 47 |
| Vistas renderizadas | 5 |
| Puntos de control comunicados | 4/4 |

La escena se configura en [`assets/scene.json`](assets/scene.json). El generador usa los atlas ilustrados de referencia, construye y exporta los modelos, comprueba los recorridos y produce vistas del GLB reimportado. El prototipo aún no ha sido probado en el motor Macroquad.

## Instalación en Claude Code

Desde el directorio de tu videojuego:

```bash
mkdir -p .claude/skills
git clone https://github.com/Tramankulu/skill_eskenatoki_gimbli.git .claude/skills/crear-escenarios-anime
```

Invoca `/crear-escenarios-anime` en Claude Code. Para otros asistentes que admitan Agent Skills, instala la carpeta completa con `SKILL.md`, `scripts`, `references` y `assets` siguiendo sus instrucciones.

## Generar la calle de ejemplo

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v0.5.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v0.5.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

Consulta `references/scene-config.md` y `references/art-direction.md`. La plantilla v0.5 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.
