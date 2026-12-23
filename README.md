# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v1.6 para generar escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Demostración · Rue des Tilleuls v1.0

![Arco de acceso al barrio artesanal](docs/img/rue-des-tilleuls-v10-arco.jpg)

*Render en primera persona del GLB reimportado en Blender. No es una ilustración conceptual ni una captura del motor en ejecución.*

| Nueva calle | Taller accesible |
| --- | --- |
| ![Calle](docs/img/rue-des-tilleuls-v10-calle.jpg) | ![Taller](docs/img/rue-des-tilleuls-v10-taller.jpg) |

![Vista general del barrio ampliado](docs/img/rue-des-tilleuls-v10-overview.jpg)

**Novedades de la skill v1.6:** generador de módulos de calle conectados por el este, arco de dovelas y colisiones, cuatro fachadas ilustradas, balcón decorativo y taller transitable. La posada que cerraba la plaza se recolocó al final de la calle. Se mantienen los interiores y escaleras anteriores.

| Datos | v0.9 | v1.0 |
| --- | ---: | ---: |
| Edificios | 18 | 24 |
| Diseños de fachada disponibles | 12 | 16 |
| Triángulos visuales | 28.586 | 39.361 |
| Texturas integradas | 51 | 55 |
| Cajas de colisión | 107 | 149 |
| Puntos de control comunicados | 13/13 | 18/18 |
| Interiores accesibles | 2 | 3 |
| Superficie accesible estimada | 507,98 m² | 689,27 m² |

Regeneración independiente del mapa principal con resultados idénticos; variante de un módulo (20 edificios) también exportada y validada con 15/15 puntos. Cero celdas alcanzables fuera del suelo. Se mantiene la reproducción en Python del ascenso y descenso del altillo. No se ha compilado ni ejecutado el ejemplo Rust/Macroquad; no hay medición de rendimiento.

Consulta [módulos de barrio](references/district-modules.md), [interiores de varias alturas](references/vertical-interiors.md), [siluetas orgánicas](references/organic-silhouettes.md), [configuración](assets/scene.json), [interiores](references/interiors.md) y [plazas](references/plazas.md).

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

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v1.0.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v1.0.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

También puedes preparar otro proyecto con `--assets-dir /ruta/escenario-existente` en lugar de `--archive`. Consulta `references/scene-config.md`, `references/art-direction.md` `references/interiors.md`  `references/plazas.md`  `references/organic-silhouettes.md`  `references/vertical-interiors.md` y `references/district-modules.md`. La plantilla v1.0 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.


Para ampliar una configuración compatible sin sobrescribirla:

```bash
python3 scripts/expand_district.py assets/scene.json /ruta/scene-ampliada.json --count 2 --seed 1944 --relocate plaza_east_inn
```
El generador actual añade módulos a una conexión oriental rectangular; no genera cualquier plano arbitrario.