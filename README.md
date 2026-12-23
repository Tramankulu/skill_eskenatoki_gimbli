# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v1.9 para crear escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Demostración · Rue des Tilleuls v1.3

![Calle con trazos de tinta](docs/img/rue-des-tilleuls-v13-calle.jpg)

*Vistas reales del modelo GLB reimportado en Blender, no ilustraciones conceptuales ni capturas del motor en ejecución.*

### Comparación de contornos
Izquierda v1.2; derecha v1.3. Misma cámara, recortes al mismo tamaño.

![Antes y después](docs/img/rue-des-tilleuls-v13-comparativa.jpg)

| Calle ajardinada | Plaza |
| --- | --- |
| ![Jardín](docs/img/rue-des-tilleuls-v13-jardin.jpg) | ![Plaza](docs/img/rue-des-tilleuls-v13-plaza.jpg) |

![Ruina](docs/img/rue-des-tilleuls-v13-ruina.jpg)

**Novedades de la skill v1.9:** 1.600 aristas automáticas de línea y 408 segmentos manuales. Cintas cruzadas de tinta cálida/fría, grosor variable, contornos internos de vegetación preservando alfa, selección por ángulo, presupuesto de geometría, pruebas unitarias, pipeline de Blender con detección de errores. Sin filtro de pantalla.

| Datos | v1.2 | v1.3 |
| --- | ---: | ---: |
| Edificios incluyendo ruina | 28 | 28 |
| Triángulos visuales | 52.684 | 65.676 |
| Texturas integradas | 61 | 61 |
| Cajas de colisión | 184 | 184 |
| Puntos de control comunicados | 23/23 | 23/23 |
| Superficie accesible estimada | 1.321,71 m² | 1.321,71 m² |

Dos rutas independientes verificadas: directa 33,2 m y norte 49,8 m. Cero celdas alcanzables fuera del suelo. Regeneración independiente idéntica (métricas de recorrido y recuento de tinta), colisiones, apoyos y puntos sin cambios. No se ha compilado ni ejecutado el ejemplo Rust/Macroquad; no hay medición de rendimiento. Contornos estáticos y selectivos, no detección dinámica de silueta. 

Consulta [contornos de tinta](references/ink-contours.md), [luz pintada y regresión](references/painted-lighting.md), [bucle y ruinas](references/loop-and-ruins.md), [módulos de barrio](references/district-modules.md), [interiores de varias alturas](references/vertical-interiors.md), [siluetas orgánicas](references/organic-silhouettes.md), [configuración](assets/scene.json), [interiores](references/interiors.md) y [plazas](references/plazas.md).

<details>
<summary>Galería de la versión anterior v1.2</summary>

![Calle](docs/img/rue-des-tilleuls-v12-calle.jpg)
![Jardín](docs/img/rue-des-tilleuls-v12-jardin.jpg)
![Plaza](docs/img/rue-des-tilleuls-v12-plaza.jpg)

</details>

<details>
<summary>Galería de la versión anterior v1.1</summary>

![Calle ajardinada](docs/img/rue-des-tilleuls-v11-ruta.jpg)
![Entrada](docs/img/rue-des-tilleuls-v11-ruina.jpg)
![Interior](docs/img/rue-des-tilleuls-v11-interior_ruina.jpg)
![Vista general](docs/img/rue-des-tilleuls-v11-overview.jpg)

</details>

<details>
<summary>Galería de la versión anterior v1.0</summary>

![Arco](docs/img/rue-des-tilleuls-v10-arco.jpg)
![Calle](docs/img/rue-des-tilleuls-v10-calle.jpg)
![Taller](docs/img/rue-des-tilleuls-v10-taller.jpg)
![Vista general](docs/img/rue-des-tilleuls-v10-overview.jpg)

</details>

<details>
<summary>Galería de la versión anterior v0.9</summary>

![Altillo](docs/img/rue-des-tilleuls-v09-altillo.jpg)
![Escalera](docs/img/rue-des-tilleuls-v09-escalera.jpg)

</details>

## Instalación en Claude Code

Desde el directorio de tu videojuego:

```bash
mkdir -p .claude/skills
git clone https://github.com/Tramankulu/skill_eskenatoki_gimbli.git .claude/skills/crear-escenarios-anime
```

Invoca `/crear-escenarios-anime` en Claude Code. Para otros asistentes que admitan Agent Skills, instala la carpeta completa con `SKILL.md`, `scripts`, `references` y `assets` siguiendo sus instrucciones.

## Generar la calle de ejemplo

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v1.3.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v1.3.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

También puedes preparar otro proyecto con `--assets-dir /ruta/escenario-existente` en lugar de `--archive`. Consulta `references/scene-config.md`, `references/art-direction.md` `references/interiors.md`  `references/plazas.md`  `references/organic-silhouettes.md`  `references/vertical-interiors.md` y `references/district-modules.md`. La plantilla v1.3 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.


Para ampliar una configuración compatible sin sobrescribirla:

```bash
python3 scripts/expand_district.py assets/scene.json /ruta/scene-ampliada.json --count 2 --seed 1944 --relocate plaza_east_inn
```
El generador actual añade módulos a una conexión oriental rectangular; no genera cualquier plano arbitrario.

Para añadir el bucle norte a una configuración compatible v1.0 (con el atlas de jardín):

```bash
python3 scripts/expand_loop.py /ruta/scene-v10.json /ruta/scene-bucle.json --left plaza_north_cafe --right lane_358_1_north
```
No es un generador arbitrario de layouts: está calibrado para el distrito rectangular original. Consulta [loop-and-ruins.md](references/loop-and-ruins.md).
