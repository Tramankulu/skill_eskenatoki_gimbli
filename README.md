# Eskenatoki Gimbli

Skill `crear-escenarios-anime` v2.0 para crear escenarios 3D originales, ilustrados y transitables, para Eginbeharraren Deia (Rust + Macroquad).

## Estándar artístico y técnico para ampliar el juego

- [Dirección artística obligatoria: texturas pintadas, colores de las ilustraciones y trazos gruesos](references/direccion-artistica.md).
- [Contratos de integración GLB de escenarios, armas y personajes y plan de extensibilidad de Rust/Macroquad](references/recursos-deia.md).

El aspecto de dibujo animado y la coherencia de la paleta son requisitos de aceptación, no efectos opcionales. La guía distingue el soporte actual de las ampliaciones de motor pendientes.

## Demostración · Rue des Tilleuls v1.4

![Contorno grueso](docs/img/rue-des-tilleuls-v14-calle.jpg)

*Vistas reales del modelo GLB reimportado en Blender, no ilustraciones conceptuales ni capturas del motor.*

### Comparación · v1.3 (izquierda) y v1.4 (derecha)

![Antes y después](docs/img/rue-des-tilleuls-v14-comparativa.jpg)

| Calle ajardinada | Plaza |
| --- | --- |
| ![Jardín](docs/img/rue-des-tilleuls-v14-jardin.jpg) | ![Plaza](docs/img/rue-des-tilleuls-v14-plaza.jpg) |

**Novedad de la skill v2.0:** contorno grueso activado por defecto incluso si no se configura linework. Radio nominal estructural 20 → 45 mm, detalles 13 → 30 mm, borde de vegetación 3 → 6 px de textura. Tinta oscura cálida/fría. Ajustes parciales permitidos y `"linework": false` para desactivarlo. Los radios explícitos de configuraciones anteriores se respetan. Los bordes son estáticos, de grosor en el mundo y no constantes en pantalla.

| Datos | v1.3 | v1.4 |
| --- | ---: | ---: |
| Aristas automáticas | 1.600 | 1.600 |
| Segmentos adicionales | 408 | 408 |
| Triángulos visuales | 65.676 | 65.676 |
| Texturas | 61 | 61 |
| Cajas de colisión | 184 | 184 |
| Puntos comunicados | 23/23 | 23/23 |
| Superficie accesible estimada | 1.321,71 m² | 1.321,71 m² |

Mismas colisiones y conectividad. Dos rutas de 33,2 m y 49,8 m. Regeneración independiente idéntica (métricas y recuentos), cinco pruebas unitarias aprobadas. No se ha compilado ni ejecutado Rust/Macroquad; no hay medición de rendimiento.

Consulta [contornos gruesos](references/ink-contours.md), [luz pintada y regresión](references/painted-lighting.md), [bucle y ruinas](references/loop-and-ruins.md), [módulos de barrio](references/district-modules.md), [interiores de varias alturas](references/vertical-interiors.md), [siluetas orgánicas](references/organic-silhouettes.md), [configuración](assets/scene.json), [interiores](references/interiors.md) y [plazas](references/plazas.md).

<details>
<summary>Galería de la versión anterior v1.3</summary>

![Calle](docs/img/rue-des-tilleuls-v13-calle.jpg)
![Comparativa](docs/img/rue-des-tilleuls-v13-comparativa.jpg)
![Plaza](docs/img/rue-des-tilleuls-v13-plaza.jpg)

</details>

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


## Reconstrucción de lugares reales — Barañáin

Nueva guía: [fidelidad geográfica y acabado ilustrado](references/real-place-art-pass.md). Se exige trabajar con plano y fotografías reales, elegir un tramo reconocible, crear atlas de fachadas propios, construir árboles cercanos con ramas en 3D y hojas por capas, y exportar sombras pintadas mediante `COLOR_0`. Las capturas deben ser del GLB reimportado, no de ilustraciones conceptuales. La guía incluye un control de calidad artístico antes de extender el escenario y distingue las pruebas geométricas de una ejecución real en Macroquad.

## Integración de mapas con Deia 0.19

[Contrato técnico de mapas](references/mapas-deia-019.md): perfiles independientes conservando el catálogo existente, `COL` y marcadores reales, huella entre servidor y cliente, sombras del motor, contorno de tinta (materiales opacos no doble cara), agrupación espacial y validación de navegación. El selector de mapas dentro del menú todavía está pendiente en el juego.

## Instalación en Claude Code

Desde el directorio de tu videojuego:

```bash
mkdir -p .claude/skills
git clone https://github.com/Tramankulu/skill_eskenatoki_gimbli.git .claude/skills/crear-escenarios-anime
```

Invoca `/crear-escenarios-anime` en Claude Code. Para otros asistentes que admitan Agent Skills, instala la carpeta completa con `SKILL.md`, `scripts`, `references` y `assets` siguiendo sus instrucciones.

## Generar la calle de ejemplo

Necesita Blender 4.x con NumPy, Python 3 con NumPy y el archivo de recursos gráficos `Rue_des_Tilleuls_v1.4.zip` (se proporciona aparte; no está incluido en este repositorio). Desde la raíz de la skill:

```bash
python3 scripts/bootstrap.py --archive /ruta/Rue_des_Tilleuls_v1.4.zip --destination /ruta/nuevo-escenario
bash scripts/run_pipeline.sh /ruta/nuevo-escenario
```

También puedes preparar otro proyecto con `--assets-dir /ruta/escenario-existente` en lugar de `--archive`. Consulta `references/scene-config.md`, `references/art-direction.md` `references/interiors.md`  `references/plazas.md`  `references/organic-silhouettes.md`  `references/vertical-interiors.md` y `references/district-modules.md`. La plantilla v1.4 ha pasado las pruebas de conectividad y reimportación de GLB en Blender. El ejemplo Rust/Macroquad aún no se ha compilado en el entorno de creación.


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
