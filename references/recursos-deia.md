# Incorporar recursos nuevos · contrato técnico v1

Esta guía complementa [modelos.md](https://github.com/Tramankulu/eginbeharren_deia/blob/main/docs/modelos.md) y la [dirección artística obligatoria](direccion-artistica.md). Verificada por lectura del código de Eginbeharraren Deia 0.15.0 (Rust, Macroquad 0.4.14); los límites de integración de abajo corresponden a esa versión. No confundir los objetivos de evolución con funcionalidades disponibles.

## Flujo de producción

1. Aprobar una lámina de concepto original y las muestras de color de la referencia.
2. Modelar en Blender, pintar atlas, hacer UV, preparar colisiones o rig según el tipo.
3. Exportar GLB 2.0 y reimportarlo en una escena vacía. Revisar varias perspectivas y primera persona.
4. Copiar a un paquete de prueba, registrar en `modelos.txt`, probar el motor y servidor si afecta al mapa.
5. Conservar fuente editable, texturas, paleta, capturas, licencia y registro de validación.
6. Crear un PR con la ficha de recurso y capturas. No sustituir recursos existentes hasta verificar regresión.

## Estructura de entrega (por recurso)

```text
recurso/
  ficha.md                  # ID, autor, referencia, licencia, versión, métricas
  arte/                     # fuente .blend, texturas originales, paleta, concept
  preview/                  # imágenes del GLB reimportado, capturas de motor separadas
  runtime/
    recurso.glb
    modelos.txt             # líneas de integración probadas (no todo el catálogo)
```

Solo el GLB y el catálogo combinado tienen que instalarse en tiempo de ejecución. Usar nombres ASCII en minúsculas, sin espacios, y rutas relativas a la carpeta del catálogo. Versionar fuentes grandes con Git LFS o como artefactos de release; no añadir archivos ajenos sin permiso. Ficha: nombre/ID estable, categoría, versión compatible, dimensiones, número de triángulos, materiales, texturas y resolución, clips, dependencias, licencia, estado de validación. Evitar rutas absolutas y lectores de contenido ejecutable.

## Exportación común

| Propiedad | Requisito |
|---|---|
| Formato | GLB 2.0 binario autocontenido, imágenes PNG/JPEG |
| Coordenadas | metros, +Y arriba en glTF, +Z frente del recurso. En Blender Z arriba; exportar +Y Up. Para mapas, comprobar [x,y,z]→[x,z,-y] |
| Geometría | triángulos, normales correctas, UV0; aplicar escala y rotaciones de objeto que proceda; no aplicar transformaciones al esqueleto sin comprobar animaciones |
| Material | Base Color/Factor y textura pintada; OPAQUE por defecto; MASK para follaje/redes; BLEND solo donde sea imprescindible |
| No depender de | Draco, Meshopt, KTX2, materiales PBR complejos, extensiones de render o shaders de Blender, morph targets o animación de materiales |
| Animación | TRS, LINEAR/STEP, claves horneadas; hasta cuatro pesos normalizados por vértice, un rig humanoide por personaje como objetivo |
| Contorno | activado por defecto; tinta gruesa de la ilustración y geometría selectiva. `contorno=no` solo si existe razón visual comprobada (p.ej. evita doble contorno) |

El cargador CPU de `src/model.rs` admite mallas, jerarquía, color base, textura, skins y animaciones. `src/arte.rs` aplica su propio material cel-shading y contorno, no reproduce exactamente el material de Blender ni KHR_materials_unlit. El corte alpha del shader de artista y su iluminación pueden variar respecto al render de exportación. Revisar ambas vistas antes de dar el recurso por aprobado.

## Presupuesto orientativo (no límite de motor)

| Recurso | Triángulos por recurso | Texturas sugeridas |
|---|---:|---|
| Personaje animado | 8.000–25.000 | 1–2 atlas de 2048 |
| Arma y brazos FPS | 5.000–15.000 | 1–2 atlas de 1024–2048 |
| Objeto pequeño | 100–2.000 | atlas compartido de 512–1024 |
| Edificio | 500–5.000 | fachada y atlas compartidos 1024–2048 |
| Barrio completo inicial | 60.000–100.000 visibles como referencia de partida | atlas reutilizados, separar por zonas |

Son objetivos artísticos iniciales, no garantía de FPS. Medir en una GTX 1060 de 6 GB y equipos inferiores; probar 1080p con bots, registrar tiempo de cuadro, memoria, cargas y draw calls. El motor parte mallas en trozos (MAX_V=3000, MAX_I=4500); minimizar materiales duplicados y organizar por zonas visibles. El skinning es en CPU: medir también con varios personajes. Reducir detalle de fondo antes que borrar el entintado o la pintura del primer plano.

## Escenarios

Estado actual: **un único rol `escenario` por catálogo activo**. El fichero incluye visual y nodos de colisión, navegación y objetivos juntos. Un GLB visual y un GLB de colisión separados, como en la skill, **no se importan automáticamente como un solo escenario**: ensamblarlos en Blender o mediante un empaquetador preservando las coordenadas. Las cajas deben existir como nodos individuales con malla. No unirlas en una sola caja.

| Nodo glTF | Función |
|---|---|
| COL_piedra_muro_001 | AABB invisible, caja de colisión; nombre por pieza |
| COL_madera_..., COL_ladrillo_..., COL_seto_..., COL_tierra_..., COL_arbol_... | Material de interacción; otros en modelos.md |
| SALIDA_ALIADOS_01, SALIDA_EJE_01 | Vacíos, mínimo uno por equipo; varios recomendados |
| BANDERA_ALIADOS, BANDERA_EJE | Vacíos de banderas |
| BOMBA_A, BOMBA_B | Vacíos de objetivos |
| PASO_001... | Vacíos para grafo de bots, distribuir entre uniones y rutas |
| LIMITE | Punto de esquina del cuadrado centrado en origen; extensión = máximo absoluto X/Z (mayor que 10 m) |

- Suelo base y=0, la física no reconoce automáticamente la geometría visual ni rampas arbitrarias. Colisiones alineadas a los ejes, separar puertas, apoyos y escalones; altura de escalón del juego 0,37 m. Jugador radio 0,33 m, altura de pie 1,8 m, agachado 1,2 m; cámara a 1,65/1,05 m. Dejar holgura y comprobar pasos en el juego, no solo en el demo externo.
- Un mapa irregular necesita barreras físicas alrededor de su región jugable: el motor tiene suelo base cuadrado. No asumir que `floor_regions` o `walk_surfaces` del JSON de la skill se interpretan solos.
- Comprobar salidas sin solapamiento, objetivos alcanzables, navegación, interiores, escaleras, límites y dos rutas entre sectores. El sol se calcula también con las cajas, por lo que un collider mal dimensionado afecta al movimiento y a sombras.
- Instalar exactamente el mismo GLB y `escala` en cliente y servidor. El motor compara huella del archivo y escala; no editar el GLB solo en un cliente. No usar texturas externas para un mapa sincronizado.

Ejemplo:
```
escenario = mapas/rue_des_tilleuls.glb escala=1
```

## Modelos visuales de soldados y armas

El catálogo actual carga cuatro modelos de soldados (dos bandos × fusil/subfusil), cuatro modelos FPS y variantes de objetos. **No admite todavía un GLB distinto por cada nación y cada uno de los 43 IDs de arma**, aunque la simulación ya contiene esas definiciones. No venderlo como soporte completo de nuevos tipos jugables.

### Soldados

```
soldado_aliado = personajes/aliado.glb altura=1.8 anim_quieto=idle anim_andar=walk anim_correr=run anim_agachado=crouch_idle anim_agachado_andar=crouch_walk anim_morir=death anim_apuntar=aim columna=Spine2
soldado_eje = personajes/eje.glb altura=1.8
soldado_aliado_subfusil = personajes/aliado_variante.glb altura=1.8
soldado_eje_subfusil = personajes/eje_variante.glb altura=1.8
```

Pies en origen, modelo de frente a +Z, rig con brazos y manos y atrezzo integrado. Nombres de clips sin espacios si se asignan explícitamente (el catálogo separa por espacios). Bucle para idle, walk, run, crouch_idle, crouch_walk; death una sola vez. Sin desplazamiento de raíz acumulativo. Probar animaciones y transiciones; el cargador dispone de sustituciones si faltan clips, pero no son excusa para omitirlos. Tercera persona con arma independiente, variantes por nación y cambio de equipamiento modular son objetivos futuros.

### Armas ilustradas FPS

```
vista_aliado_fusil = armas/aliado_fp.glb cadera=0.16/-0.15/0.28 apuntar=0/0/0.2
vista_aliado_subfusil = armas/aliado_variante_fp.glb
vista_eje_fusil = armas/eje_fp.glb
vista_eje_subfusil = armas/eje_variante_fp.glb
```

El modelo integra mangas/brazos y atrezzo. Orientación +Z hacia delante; origen coincidente con el punto de alineación de la vista, marcador vacío `boca` para el efecto visual o ajuste `boca=x/y/z`. No usar datos de fabricación. `cadera` y `apuntar` son desplazamientos de cámara del juego (derecha/arriba/delante, metros visuales); calibrar en vista real. El motor interpola posición y simula movimiento al correr y retroceso visual. Solo reproduce clip idle opcional; en el gesto de golpe de culata recurre al modelo procedural. No prometer que clips nuevos de recarga o golpe se reproducen sin ampliar el motor. Entregar esas poses como recursos de animación para la futura integración. Los modelos no alteran reglas de simulación, daño, colisiones de personaje ni protocolo.

### Atrezzo

Roles actuales: `arbol`, `arbol2`, `arbol3`, `tanque`, `carro`, `barril`, `paja` (variantes numéricas); sustituyen colocaciones del pueblo procedural, no crean objetos ni colisiones nuevas. En escenario ilustrado introducirlos como parte del GLB y crear caja COL si corresponde.

## Instalar y comprobar

El motor lee **el primer modelos.txt encontrado** en sus rutas de búsqueda. Un catálogo parcial en la carpeta de usuario no se fusiona con el de instalación. Para probar, hacer copia del catálogo completo y editar sus líneas; no eliminar la instalación existente.
```bash
DEIA_MODELOS=/ruta/al/paquete cargo run --release
DEIA_MODELOS=/ruta/al/paquete DEIA_CAPTURA=/ruta/capturas cargo run --release
cargo test --release --test modelos
cargo test --release --test mapa
cargo test --release --test red
```
Para probar servidor usar `DEIA_MODELOS` apuntando al mismo mapa y escala con `cargo run --release --bin eginbeharraren-deia-server`. Los archivos ausentes se descartan y se utilizan modelos de código; una partida que abre no demuestra que el GLB se haya cargado. Revisar mensajes "Modelo no válido" y "Escenario no válido", además de las capturas. Las pruebas existentes de mapa prueban el pueblo base; añadir pruebas de recorrido para cada mapa externo, no inferir que esas pruebas lo validan.

## Plan de extensibilidad (pendiente de implementación)

Separar catálogo visual del contenido autoritativo. Mantener `modelos.txt` como compatibilidad v1 y añadir un registro de manifiestos con `schema_version`, ID estable, tipo, versión, archivos relativos, licencias, referencias artísticas y metadatos. Propuesta de jerarquía: `maps/<id>/`, `characters/<id>/`, `weapons/<id>/`, `props/<id>/`. El selector de mapa debe recibir un ID, no una ruta enviada por otro cliente.

| Etapa | Trabajo y criterio de aceptación |
|---|---|
| A · Arte ampliable | Reemplazar arrays fijos de `ArtSet` por registros por nación e ID de arma con fallback a roles antiguos; cargar solo IDs existentes, mantener simulación intacta. Probar 4 naciones, varios IDs y GLB ausente. |
| B · Mapas seleccionables | Inventario de mapas, selección local y del servidor, límites, metadatos físicos y comprobación de huella. Probar dos mapas distintos y rechazo de discrepancias. |
| C · Personajes/equipamiento | Rig común, armas separables del soldado, clips y sockets visuales, transición FPS de todas las poses; conservar fallback si falta animación. |
| D · Contenido jugable | Manifiestos versionados y validados por servidor, IDs no reciclados y protocolo compatible; nuevo contenido de simulación requiere pruebas de red, bots, UI y traducciones. |
| E · Calidad y CI | Validador estricto de catálogo, GLB y referencias, prueba de mapa real sin GPU, pruebas de movimiento y capturas del motor para regresión. Medir rendimiento y conservar fallback. |

**Definición de terminado:** añadir una nueva variante visual compatible no debe requerir tocar código Rust; añadir un nuevo mapa ha de requerir un paquete y su registro. Un cambio de reglas jugables sí requiere aprobación del servidor, validación y pruebas de compatibilidad. Ninguno de los pasos pendientes se declara implementado solo por estar documentado.
