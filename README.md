# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v1.3 para generar escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Demostración · Rue des Tilleuls v0.7

![Plaza del modelo GLB de Rue des Tilleuls](docs/img/rue-des-tilleuls-v07-plaza.jpg)

*Render en primera persona del GLB reimportado en Blender. No es una ilustración conceptual ni una captura del juego en ejecución.*

| Fuente de piedra | Puestos de mercado |
| --- | --- |
| ![Fuente](docs/img/rue-des-tilleuls-v07-fuente.jpg) | ![Mercado](docs/img/rue-des-tilleuls-v07-mercado.jpg) |

![Vista general del modelo](docs/img/rue-des-tilleuls-v07-overview.jpg)

**Novedades de la skill v1.3:** plazas conectadas mediante regiones de suelo, cuatro nuevos diseños de fachada, fuente, puestos y bancos modulares, validación de superficie accesible y cámara ortográfica para revisar el plano. Se mantienen los dos interiores de v0.6.

### ¿Qué genera?

- Escenarios 3D originales con fachadas, cubiertas y vegetación pintadas.
- Materiales unlit, sombras dibujadas y recortes vegetales.
- GLB visual y físico, JSON de colisiones, spawns y rutas comprobadas.
- Blender editable y ejemplo Rust/Macroquad.
- Renders de revisión del GLB exportado, separados de los conceptos.

| Datos | v0.6 | v0.7 |
| --- | ---: | ---: |
| Edificios | 11 | 18 |
| Diseños de fachada | 8 | 12 |
| Triángulos visuales | 12.240 | 18.667 |
| Texturas integradas | 40 | 47 |
| Cajas de colisión | 57 | 90 |
| Vistas renderizadas | 7 | 11 |
| Puntos de control comunicados | 6/6 | 10/10 |
| Interiores | 2 | 2 |

v0.7: 489,81 m² de superficie alcanzable estimada, sin celdas alcanzables fuera del suelo. Regeneración completa desde los recursos fuente comprobada con resultados idénticos en la validación. La prueba es offline, no una ejecución de Macroquad.

Consulta [la configuración](assets/scene.json), [interiores](references/interiors.md) y [plazas](references/plazas.md).

<details>
<summary>Galería de la versión anterior v0.6</summary>

![Calle principal](docs/img/rue-des-tilleuls-v06-sur.jpg)
![Cocina](docs/img/rue-des-tilleuls-v06-cocina.jpg)
![Almacén](docs/img/rue-des-tilleuls-v06-almacen.jpg)

</details>

## Instalación en Claude Code

Desde el directorio de tu videojuego:

```bash
mkdir -p .claude/skills
git clone https://github.com/Tramankulu/skill_eskenatoki_gimbli.git .claude/skills/crear-escenarios-anime
```

Invoca `/crear-escenarios-anime` en Claude Code. Para otros asistentes que admitan Agent Skills, instala la carpeta completa con `SKILL.md`, `scripts`, `references` y `assets` siguiendo sus instrucciones.

## Generar la calle de ejemplo

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v0.7.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v0.7.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

También puedes preparar otro proyecto con `--assets-dir /ruta/escenario-existente` en lugar de `--archive`. Consulta `references/scene-config.md`, `references/art-direction.md` `references/interiors.md` y `references/plazas.md`. La plantilla v0.7 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.
