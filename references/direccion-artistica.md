# Dirección artística obligatoria · Eginbeharraren Deia

**Objetivo: que el jugador sienta que camina dentro de una ilustración de animación tradicional**, no dentro de un modelo 3D realista con filtro. Las ilustraciones aprobadas por Ion son el patrón visual de referencia; se priorizan sus colores, trazos, proporciones, atmósfera y pinceladas frente a cualquier estilo genérico. El proyecto emplea recursos originales, no copias de mapas, personajes o archivos de otros videojuegos.

## Referencias

| Escenarios | Personajes y equipamiento |
|---|---|
| ![Calle normanda ilustrada](https://github.com/Tramankulu/eginbeharren_deia/blob/main/docs/referencias/carentan-calle.jpg) | ![Lámina de referencia](https://github.com/Tramankulu/eginbeharren_deia/blob/main/docs/referencias/hoja-1.jpg) |

Consultar también [hoja 2](https://github.com/Tramankulu/eginbeharren_deia/blob/main/docs/referencias/hoja-2.jpg) y [hoja 3](https://github.com/Tramankulu/eginbeharren_deia/blob/main/docs/referencias/hoja-3.jpg). Para cada recurso nuevo, adjuntar la referencia concreta aprobada y capturas del recurso real. Si la referencia está fuera del repositorio, registrar su identificador y conservar una copia autorizada junto al proyecto de arte.

## 1. Texturas y color: condición de aceptación

- Pintar **el aspecto final de la superficie**: color local, pinceladas, manchas de acuarela/gouache, oclusión, bordes y luces suaves. No utilizar fotografías, ruido PBR, brillos metálicos realistas, normales de poros ni materiales plásticos.
- Escoger la paleta muestreando zonas representativas de la ilustración aprobada (luz, medio tono, sombra, tinta). Guardar una lámina de muestras y su asociación a materiales; trabajar en sRGB. Las sombras no deben ser el mismo color oscurecido a negro: usar azul, violeta, verde frío según la referencia. Reservar colores vivos para los acentos.
- Mantener coherencia cromática entre escenario, manos, armas, personajes, UI y cielo; comprobar todos en la misma iluminación. No imponer una paleta prefabricada contra la referencia.
- Evitar iluminación horneada contradictoria con la dirección del sol. Sombras pequeñas de contacto y pliegues pintados pueden convivir con una iluminación suave de motor, pero evitar doble sombreado.
- Contornos **gruesos por defecto**, cálidos en zona iluminada y fríos en sombra; variar el grosor de forma orgánica. Reforzar siluetas y separaciones importantes, no la triangulación. Sombras de textura y contorno interior fino pueden coexistir con el trazado principal grueso.
- Los siguientes colores son ejemplos orientativos (no son muestras medidas de las ilustraciones): crema piedra #DCC7A0, sombra piedra #7E8395, teja/pizarra #526878, verde apagado #6F8260, terracota #AA7054, tinta cálida #40332E, tinta fría #323B48. Sustituirlos por muestras de la referencia cuando se disponga de ella.
- Asegurar que la textura conserva el dibujo a resolución de juego; no reducir hasta borrar líneas, ni usar un borde blanco en vegetación recortada.

## 2. Escenarios

- Fachadas pintadas completas en alzado ortogonal; no solo una textura repetida de ladrillo. Cada edificio necesita variaciones de ventanas, marcos, postigos y desgaste coherentes con la ilustración.
- Volumen real donde cambia la silueta, entrantes reales en puertas/ventanas transitables, tejados ligeramente irregulares, piedras redondeadas, ruinas asimétricas. No hacer todas las aristas con el mismo bisel perfecto.
- Pavimento ilustrado con juntas orgánicas, hierba, manchas y sombras de árboles. Vegetación pintada con varias capas recortadas, masas de color y transparencia sin halos.
- Mantener el color más saturado y el contraste de primer plano; suavizar el fondo con perspectiva atmosférica. El cielo también debe ser pintado.
- En primera persona, revisar la fachada de cerca y de lejos, en dos sentidos, junto a vegetación, interiores y esquinas. Las imágenes conceptuales no sustituyen capturas del GLB.

## 3. Personajes

- Rostros originales expresivos, proporciones estilizadas moderadas, silueta clara, ojos y cejas legibles. Diferenciar uniformes y equipamiento de cada ejército sin caricaturas ni símbolos de odio.
- Pliegues, costuras, correajes y botas dibujados en la textura, con líneas selectivas y tonos cálidos/fríos. Evitar piel fotorrealista, brillo de plástico y detalle de ruido.
- Lámina frontal, trasera, lateral y tres cuartos; cabeza cercana; poses quieto, al andar, correr, agachado y apuntar. El mismo personaje debe conservar paleta y proporciones.
- Revisar deformaciones del esqueleto, manos, hombros y ropa en cada pose en el modelo exportado.

## 4. Armas y manos en primera persona

- Modelos originales de atrezzo de época, con silueta reconocible, madera y metal pintados, reflejos simplificados y contornos gruesos. No planos de fabricación ni mecánica real: el recurso es estrictamente visual.
- Las mangas, guantes/manos y accesorios siguen la paleta y el trazo del personaje del mismo ejército.
- Entregar perspectivas ortográficas de diseño y vistas desde la cámara FPS de quieto, apuntando, corriendo y gesto de golpe de culata. **Todas** las vistas FPS deben mantener la cámara desde los ojos del personaje, incluyendo el golpe; no sustituir por tomas externas.
- Validar que el modelo no tapa indebidamente el centro de pantalla, las manos no se atraviesan y el trazo se lee sin exagerar el ruido. Mantener el diseño en todas las poses.

## 5. Control de calidad

- [ ] Referencia aprobada identificada y paleta muestreada, con luz, sombra y tinta.
- [ ] Texturas originales ilustradas; sin fotografía ni apariencia PBR realista.
- [ ] Bordes gruesos selectivos visibles a distancia de juego.
- [ ] Sombras pintadas y color coherentes; sin efecto plástico, sin doble sombra fuerte.
- [ ] Capturas reales del GLB reimportado (no nuevas imágenes conceptuales).
- [ ] Capturas del motor cuando se pueda ejecutar: mismo encuadre y contraste; no confundirlas con Blender.
- [ ] Geometría, animaciones, colisiones y rendimiento revisados según la [guía técnica](recursos-deia.md).
- [ ] Fuente editable, autoría y permisos de distribución registrados.

Un recurso que técnicamente carga pero no se parece a las ilustraciones **no se considera terminado**. Si la prueba de motor no existe, marcarla como pendiente.
