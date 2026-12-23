# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v1.5 para generar escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Demostración · Rue des Tilleuls v0.9

![Habitación superior del GLB](docs/img/rue-des-tilleuls-v09-altillo.jpg)

*Render en primera persona del GLB reimportado en Blender. No es una ilustración conceptual ni una captura del motor en ejecución. La ventana es un panel pintado, no una abertura.*

| Escalera transitable | Calle exterior conservada |
| --- | --- |
| ![Escalera](docs/img/rue-des-tilleuls-v09-escalera.jpg) | ![Exterior](docs/img/rue-des-tilleuls-v08-sur.jpg) |

**Novedades de la skill v1.5:** interiores de dos alturas, 14 peldaños de madera, altillo a 2,7 m, superficies de apoyo, barandilla y atlas de mobiliario ilustrado. El controlador de ejemplo sigue alturas discretas sin salto ni caída libre. La validación offline añade grafo por altura y reproducción de la lógica de movimiento en Python (subida y vuelta).

| Datos | v0.8 | v0.9 |
| --- | ---: | ---: |
| Edificios | 18 | 18 |
| Diseños de fachada | 12 | 12 |
| Triángulos visuales | 28.146 | 28.586 |
| Texturas integradas | 47 | 51 |
| Cajas de colisión | 90 | 107 |
| Puntos de control comunicados | 10/10 | 13/13 |
| Niveles de apoyo alcanzables | 1 | 15 |
| Superficie accesible estimada | 495,46 m²* | 507,98 m² |

* v0.8 recalculada con el nuevo validador para comparar de manera consistente. Las superficies son estimaciones de celdas alcanzables, no superficie arquitectónica.

Regeneración independiente desde los recursos fuente comprobada con resultados idénticos. Cero celdas alcanzables fuera del suelo. Se verificaron ascenso y descenso por reproducción de las reglas en Python. No se ha compilado ni ejecutado el ejemplo Rust/Macroquad; no hay medición de rendimiento.

Consulta [interiores de varias alturas](references/vertical-interiors.md), [siluetas orgánicas](references/organic-silhouettes.md), [configuración](assets/scene.json), [interiores](references/interiors.md) y [plazas](references/plazas.md).

<details>
<summary>Galería de la versión anterior v0.8</summary>

![Plaza](docs/img/rue-des-tilleuls-v08-plaza.jpg)
![Vista general](docs/img/rue-des-tilleuls-v08-overview.jpg)

</details>

## Instalación en Claude Code

Desde el directorio de tu videojuego:

```bash
mkdir -p .claude/skills
git clone https://github.com/Tramankulu/skill_eskenatoki_gimbli.git .claude/skills/crear-escenarios-anime
```

Invoca `/crear-escenarios-anime` en Claude Code. Para otros asistentes que admitan Agent Skills, instala la carpeta completa con `SKILL.md`, `scripts`, `references` y `assets` siguiendo sus instrucciones.

## Generar la calle de ejemplo

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v0.9.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v0.9.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

También puedes preparar otro proyecto con `--assets-dir /ruta/escenario-existente` en lugar de `--archive`. Consulta `references/scene-config.md`, `references/art-direction.md` `references/interiors.md`  `references/plazas.md`  `references/organic-silhouettes.md` y `references/vertical-interiors.md`. La plantilla v0.9 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.
