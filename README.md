# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v1.4 para generar escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Demostración · Rue des Tilleuls v0.8

![Calle principal del GLB v0.8](docs/img/rue-des-tilleuls-v08-sur.jpg)

*Render en primera persona del GLB reimportado en Blender. No es una ilustración conceptual ni una captura del motor en ejecución.*

| v0.7 | v0.8 |
| --- | --- |
| ![Antes](docs/img/rue-des-tilleuls-v07-sur.jpg) | ![Después](docs/img/rue-des-tilleuls-v08-sur.jpg) |

![Plaza y mercado v0.8](docs/img/rue-des-tilleuls-v08-plaza.jpg)
![Vista general](docs/img/rue-des-tilleuls-v08-overview.jpg)

**Novedades de la skill v1.4:** módulo de siluetas orgánicas, tejados curvos continuos, aleros irregulares, ruina con abertura superior real y vigas expuestas, árboles con raíces y copas por capas y un atlas de superficies de tinta y gouache. El modo es opcional; las configuraciones anteriores siguen disponibles.

| Datos | v0.7 | v0.8 |
| --- | ---: | ---: |
| Edificios | 18 | 18 |
| Diseños de fachada | 12 | 12 |
| Triángulos visuales | 18.667 | 28.146 |
| Texturas integradas | 47 | 47 |
| Cajas de colisión | 90 | 90 |
| Puntos de control comunicados | 10/10 | 10/10 |
| Interiores | 2 | 2 |
| Superficie accesible estimada | 489,81 m² | 489,81 m² |

Regeneración independiente desde los recursos fuente comprobada con resultados de validación idénticos. Sin celdas alcanzables fuera del suelo. La prueba es offline, no una ejecución de Macroquad. No hay medición de rendimiento ni físicas verticales.

Consulta [el módulo de siluetas orgánicas](references/organic-silhouettes.md), [la configuración](assets/scene.json), [interiores](references/interiors.md) y [plazas](references/plazas.md).

<details>
<summary>Galería de la versión anterior v0.7</summary>

![Plaza](docs/img/rue-des-tilleuls-v07-plaza.jpg)
![Fuente](docs/img/rue-des-tilleuls-v07-fuente.jpg)
![Mercado](docs/img/rue-des-tilleuls-v07-mercado.jpg)

</details>

## Instalación en Claude Code

Desde el directorio de tu videojuego:

```bash
mkdir -p .claude/skills
git clone https://github.com/Tramankulu/skill_eskenatoki_gimbli.git .claude/skills/crear-escenarios-anime
```

Invoca `/crear-escenarios-anime` en Claude Code. Para otros asistentes que admitan Agent Skills, instala la carpeta completa con `SKILL.md`, `scripts`, `references` y `assets` siguiendo sus instrucciones.

## Generar la calle de ejemplo

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v0.8.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v0.8.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

También puedes preparar otro proyecto con `--assets-dir /ruta/escenario-existente` en lugar de `--archive`. Consulta `references/scene-config.md`, `references/art-direction.md` `references/interiors.md`  `references/plazas.md` y `references/organic-silhouettes.md`. La plantilla v0.8 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.
