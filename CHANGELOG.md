# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); el proyecto usa
[versionado semántico](https://semver.org/lang/es/). La versión vive en `trawlkit.__version__`.

## [Sin publicar]

### Añadido
- `portal.yaml`: manifiesto que leen el Portal de datos pesqueros y los demás proyectos (versión, DOI,
  endpoints estables de la API, grupos de rutas experimentales y especies compartidas con el catálogo común
  de MarArg). `tests/test_portal.py` comprueba que coincida con el código y avisa de rutas nuevas sin declarar.

### Corregido
- **API en Render**: `/health` responde al instante y ya no carga el catálogo de redes. Con la CPU del
  plan gratuito (0,15 CPU), esa carga superaba los 5 s del chequeo de salud. Los reintentos la
  recalculaban en paralelo y el servicio dejaba de responder: los despliegues del 9 y del 11 de
  diciembre de 2026 fallaron por tiempo de espera. Las redes y el resumen del catálogo se cargan
  una sola vez, en segundo plano al arrancar, aunque lleguen varios pedidos a la vez.
- **Despliegue de la API**: la comprobación del contrato de la API en línea pasó del flujo «Docs»
  a un flujo propio («Contrato de la API») que corre cuando Render termina de desplegar. Render
  espera a todos los checks del commit, y ese job esperaba hasta 20 minutos a la API nueva, así
  que demoraba el despliegue.

## [1.2.1] - 2026-12-08

### Metadatos
- Autor con ORCID y sin correo público en PyPI, `CITATION.cff` y Zenodo; enlaces a GitHub, PyPI, el DOI y el
  preprint del modelo en Excel; más palabras clave y clasificadores.


Correcciones de coherencia entre el resultado principal, la economía y el optimizador, y en buques
grandes.

- **Fase 20.6**: la economía, el optimizador y la proyección de flotas usan la demanda, el tiro y
  el cable del motor; los aparejos de tangones y dobles cuentan las dos redes.
- **Fase 20.7**: el estado de cada errata sale de una sola fuente; lastre, cable y velocidad máxima
  coherentes en buques de más de 2000 hp; textos del libro y de la app.
- Paridad del motor sin conexión con tolerancia de 6 % en la selectividad; la CI web corre en
  Ubuntu 24.04.
- El modo `excel`, el caso FAO A-3 y los valores dorados del libro original no cambian.

### Corregido
- **Velocidad máxima «> 5 kn» en todas las tablas (Fase 20.8)**: el resumen del motor agrega
  `max_speed_beyond_grid` (y `propeller_max_speed_beyond_grid`) junto a `max_speed_kn`, que sigue
  numérica; la tabla de ventanas del informe, el resumen del informe (HTML y XLSX), la CLI
  `trawlkit run` y la tabla «Resistencia y velocidad» de la app dicen «> 5» en lugar de «5» con la
  red de IAT 151/18 y el Angelescu. La A-3 no cambia.
- **Coherencias de erratas, aparejo y textos (Fase 20.7)**: (1) la errata
  `fridman_dp_warp_saturation` figuraba en «Notas y erratas» como «corregida — se aplica la
  fórmula correcta» aunque su descripción, `docs/erratas.md` y la Fase 20.5 dicen que sólo se
  documenta (Δn = 0, no significativo), y `net_weight_ignores_panel_count` como reproducida aunque
  el modo corregido la corrige: la app deducía el estado de una lista propia desactualizada. Ahora
  cada `Erratum` declara su tratamiento (`ErratumTreatment`: según el modo, corregida, reproducida o
  documentada) y su nota; `Erratum.status(compat)` es la única fuente para la tabla del informe, la
  CLI, `GET /errata` (campos nuevos `treatment`, `status_excel`, `status_corrected`, `note`), la
  app y los indicadores del README: en modo corregido 24 corregidas, 2 reproducidas y 2
  documentadas (antes la app decía 24 · 3 · 1). `docs/erratas.md` gana la columna de estado y
  `tests/test_errata_status.py` y `NotesErrata.test.tsx` verifican que el estado mostrado sea el
  declarado. (2) Red `inidep_iat151_va355_construida` con el BIPO Víctor Angelescu (modo
  corregido, `service.build_case`): el lastre mínimo (461 kg) superaba al máximo (454 kg) porque la
  regla del libro (modificada a 1 kn, estándar a 3 kn) supone que el lastre de Fridman crece con la
  velocidad, y con 2855 BHP domina el término 0,8·FT/4, que baja; en modo corregido los límites son
  la envolvente de las dos redes entre 1 y 3 kn (450–462 kg; en la A-3 igual que el libro) con la
  nota `ballast_limits`. El cable de 18 mm «no cumplía la rotura» (18,46 t frente a 28,46 t)
  porque el catálogo del libro termina en 18 mm y el Ø de Pérez Águila pide 28 mm a esa potencia;
  la selección automática en modo corregido suma los cables genéricos del catálogo de componentes
  cuando ninguno del libro alcanza y, si ninguno cumple además el Ø, toma el más delgado que cumple
  la rotura: 26 mm, 32,4 t (notas `warp_catalogue` y `warp_diameter`; el optimizador elige igual).
  IAT 151/18 no da el diámetro del cable de remolque, así que no se agrega a la red (IC 016/24 da
  20 mm para los guinches del buque). La velocidad máxima se informaba como 5 kn, el final de la
  grilla, rotulada «tiro disponible = resistencia»: ahora `SpeedWindow.beyond_grid` la marca y el
  motor (nota `max_speed`), el informe y la app dicen «> 5 kn (fuera de la grilla)». (3) Libro: el
  capítulo 32 dice «115 valores medidos (114 lances y 1 media de campaña)» en los dos lugares;
  `catalogo_fuentes` describe cómo la app muestra los borradores (catálogo con «Mostrar
  borradores», selector experto con «(borrador)»; el modo guiado y los lotes sólo usan
  publicadas); la nota de la simulación decía AV «dentro del 10–20 %» de DynamiT y ahora da el
  rango de la tabla del capítulo 21 (−8 % a +22 % con resolución 6, hasta +41 % con la 3). (4) La
  introducción del catálogo nombra FAO, BOBP, SEAFDEC e INIDEP, y en el modo experto cambiar la red
  principal a una de otro aparejo reemplaza la red de comparación por una del mismo aparejo
  (`comparisonAfterChange`, como el modo guiado) en vez de dejar la A-3 modificada junto a una
  langostinera. La A-3, el modo `excel` y los valores dorados no cambian.
- **Economía y optimizador con los números del motor (Fase 20.6)**: con el tangonero
  `ar_tangonero_1998` y la red `inidep_ito043_tangonera_inidep` la pestaña Economía decía «A ninguna
  velocidad del rango el buque tiene tiro con reserva» mientras el resultado del caso daba 128 % de
  reserva a 2 kn. `optimize.Evaluator` (que usan la economía, el optimizador y los lotes)
  recalculaba por su cuenta: (1) la demanda era la de una sola red (`warps.total`), sin el resto del
  arte de tangones, gemelo o vara ni el rozamiento con el fondo, y el tiro el de un solo buque en la
  pareja; ahora son los de la ventana de velocidad del motor (`performance.design`); (2) el cable se
  verificaba con los del libro (no el de 24 mm de la fuente) y con la resistencia de una red; ahora
  con los que elige el motor (`_case_warps`) y la carga de cada cable (`model.warp_load_kgf`); (3)
  la tijera y el cable se calculaban a 1 kn y la separación de Fridman, la superficie requerida, la
  flotación y la AH de `Dim!F61` se promediaban sobre la malla fina (DP 7,7 m en lugar de 17,5 m en
  la tangonera); ahora la velocidad de diseño es la del caso y los promedios usan sus velocidades
  (`DesignCase.averaging_speeds_kn`, interno); (4) fijaba las boyas de la spec y el motor elegía
  otro diámetro (+1,5 % de demanda con la A-3 y el `bip_capitan_canepa`); (5) con el método
  camaronero o la vara la AH era la DPA de Fridman con el tope geométrico del libro (2,7
  m en la tangonera, 2,8 m en la vara) y ahora es la del motor (`DesignCase.fixed_opening`), con su
  AV; (6) el área y el volumen barridos por hora y la energía por m² cuentan las bocas de todas las
  redes, como el modo guiado (Fase 19.8d). Tangonero a 2 kn: demanda 1808 → 3582 kgf (motor 3582),
  AH 2,7 → 14,4 m, factible de 1,5 a 2,75 kn. La A-3, el modo `excel` y los valores dorados no
  cambian. Capítulos 20 y 37 actualizados.

## [1.2.0] - 2026-10-29

Catálogos con datos técnicos, flota y aparejos argentinos, langostino y merluza.

- **Fase 19**: inglés completo en los datos; física de materiales en el cálculo y la simulación;
  563 componentes con fuente; portones con polares medidas, fabricantes y elección automática;
  flota argentina y tiro por hélice; aparejos de tangones, doble y de vara; redes con plano
  público (INIDEP, SEAFDEC, Seafish, FAO); abertura calibrada de las redes langostineras.
- **Fase 20**: 1000 portones (Thyborøn, Polar, Poly-Ice); superficie del portón corregida por
  encima de la potencia del libro; validación con redes de merluza del INIDEP frente a 115 lances
  medidos y DynamiT; calibración del portón polivalente; ejercicios y laboratorio de langostino.
- El modo `excel`, el caso FAO A-3 y los valores dorados del libro original no cambian.

### Cambiado
- **Todos los tamaños de los portones de fabricante (Fase 19.8a)**: se quita el tope de 10 tamaños
  por línea de los portones de Vónin y Morgère; relectura del 2026-10-28 de las páginas de
  producto de Vónin y del catálogo Morgère 2025. Storm 2 pasa de 10 a 14 tamaños (3–16 m²),
  Tornado de 10 a 11 (3–13 m²), Twister sigue con sus 8 (6–13 m²); OvalFoil de 10 a 21 (OF0–OF20),
  PolyFoil de 10 a 19 (PF0–PF18) y PFPE de 10 a 17 con su largo (PFPE01–PFPE12). Los valores ya
  cargados coinciden con la relectura. Catálogo de portones: 98 → 130 ítems (componentes: 564 →
  596). El tope de 10 sigue para las demás líneas de fabricante. Prueba nueva: con cada buque del
  catálogo la elección de portón no falla y la superficie crece con la potencia.
- **Inglés completo en los datos (Fase 19.0)**: los tipos de fondo, los escenarios de
  ensuciamiento y las especies se traducen en el motor (`data/i18n/en/data.yaml`), así llegan en
  inglés a la API, la app y el libro; el rótulo de L50 de la incertidumbre usa el nombre traducido.
  En inglés, las siglas de hélice son FP, FP+N, CP y CP+N (motor, informes, ejercicios, app y
  libro); en español siguen PF, PF+T, PV y PV+T.

### Corregido
- **Separación de portones calibrada con lances medidos (Fase 20.5)**: sólo en modo corregido.
  (1) **CL efectivo del portón polivalente sin polar publicada** (aplicado; `door_type:
  polyvalent`, `catalog.door_from_params` marca `polar_published`): ×
  `rigging.POLYVALENT_CL_EFFECTIVE_FACTOR` = 0,80, ajustado a la DP media de los 52 lances de
  IAT 151/18 (`fieldcheck.polyvalent_cl_fit`, 0,796) y verificado con el Inf. Téc. 66 (+39 → +11 %)
  e IC 041/25 (+51 → +21 %); también en la polar dinámica del simulador. Procedencia nueva
  *calibrada* (`ProvenanceKind.CALIBRATED`, rótulo «Calibrado»/«Calibrated» en la app). En los 115
  lances medidos el desvío medio absoluto de la DP baja de 19,5 a 7,1 % y la fracción dentro de
  ±20 % sube de 48 a 93 %; las series con SPF de polar publicada no cambian. (2) **Corrección de
  cable de la DPA de Fridman, ajustada y no aplicada**: (Ls/Ls_tabla)^Δn (`rigging.dp_warp_factor`,
  `fridman_spread(warp_factor=…)`, 1 con el cable de la tabla) ajustada por mínimos cuadrados en
  log a los 103 lances con cable publicado de IAT 151/18, IC 012/21 e IC 016/24 con validación
  cruzada dejando una serie afuera (`fieldcheck.warp_exponent_fit`): Δn = 0,105 ± 0,091, intervalo
  del 95 % [−0,08; 0,29], no significativo, así que `rigging.DP_WARP_EXPONENT_CORRECTION` = 0 y la
  saturación queda como desvío documentado (errata `fridman_dp_warp_saturation`, «documentada» en
  ambos modos). `DesignCase.calibrated` (por defecto `True`) apaga la calibración. El capítulo
  «Validación con redes de merluza» compara antes y calibrado, con el ajuste, la validación cruzada,
  por qué no se aplica la corrección de cable y el trabajo futuro; `docs/erratas.md` registra la
  errata. El modo `excel`, la A-3 y los valores dorados no cambian.
- **Superficie del portón por encima de la potencia del libro (Fase 20.1b)**: la superficie
  requerida (`Port!F212`/`F215`, 20 % de FT sobre (ρ/g)·CD·v²) es lineal en la potencia y está
  calibrada para los buques A-3 de 150–180 HP; extrapolada a la flota pedía 23–46 m² de portón
  plano a 2100–4159 BHP. En modo corregido, por encima de 180 BHP (la potencia que da FT), se
  multiplica por (180/BHP)^0,35: exponente 0,65 del ajuste a las tablas de portones del *Workbook*
  (0,646) y de Fishbuster (0,656), `rigging.DOOR_AREA_POWER_EXPONENT`. Una sola función,
  `rigging.required_area_summary(bhp=…)`, la usan la etapa de portones (que guarda también el
  valor del libro y el factor), `select_doors`, el optimizador, el informe, la API y la app; el
  caso lleva la nota `door_area_power_extrapolation` y la errata nueva del mismo nombre está en
  `docs/erratas.md` con la tabla de la flota frente a Fishbuster y los portones del INIDEP. El
  Holmberg pasa de 23,2 a 9,8 m², el Angelescu de 31,5 a 12,0 m² y el congelador de 4159 BHP de
  45,9 a 15,3 m²; toda la flota tiene portón candidato. El modo `excel`, el caso A-3 y los valores
  dorados no cambian (factor 1 hasta 180 HP). Capítulos 15 y 34 con la explicación y la figura de
  superficie contra potencia.
- **Cable de remolque de la fuente y comparación entre langostineras (Fase 19.9)**: (1) las seis
  tangoneras del INIDEP traen el cable de su fuente (`design.warp_diameter_mm` y `warp_core`,
  transcriptos): 24 mm con alma de acero en ITO 043/2022 e IAT 75/2023 y 22 mm en IAT 27/2019
  (antes, 18 mm por la regla de potencia del libro, con aviso `warp_undersized` en tres redes).
  `catalog.source_warp` toma el genérico `wire_6x19_991_{d}mm` del catálogo de componentes, con
  una nota; lo usan `catalog_case` y la API, y un `warp_id` elegido manda. Con él ninguna de las
  seis queda por debajo de la rotura mínima. La A-3 y los valores del libro no cambian. (2) En el
  modo guiado, «Comparar con otra red» propone primero una red publicada del mismo aparejo (con
  una tangonera, otra langostinera; con la A-3, la A-3 modificada), el desplegable las ordena
  primero y, al cambiar de red, una de comparación de otro aparejo se reemplaza por una del mismo.
- **Tangoneras en la app (Fase 19.8d)**: (1) con un buque elegido y sin portón, una red del
  catálogo usaba el portón de la A-3 (1,8 m²) aunque la app decía «Del plano»: las tangoneras del
  INIDEP abrían a la mitad (AH 6,8 m en lugar de 14,4 m). Ahora la API usa el portón y los
  parámetros del aparejo de la fuente (`catalog.source_door`/`source_params`, como el caso propio
  de la red) y el modo guiado ofrece «Del plano». (2) El resumen trae `cfp_av_limit_m` cuando rige
  la Res. CFP 7/2018; el modo guiado lo muestra como semáforo («Abertura vertical: límite legal»)
  y la tarjeta de AV con una insignia. (3) El modo guiado rotula AH, AV y la DP de cada red y el
  área barrida suma las bocas de las dos redes. (4) Rótulos del resumen para `opening_method`,
  `door_spread_m` y el aparejo traducido; la tarjeta de AV ya no dice «Suzuki» con el método
  camaronero. (5) La simulación compara con las aberturas del método camaronero, no con las de
  Fridman. (6) Las descripciones de las erratas del libro se traducen al inglés.
- **Diámetro de las boyas de la spec (Fase 19.8)**: cuando la red del catálogo trae sus boyas
  (`floats.count` y `floats.diameter_mm`), el motor tomaba la cantidad pero elegía el diámetro del
  catálogo de flotadores (p. ej. 300 mm en lugar de los 200 mm de la IAT 27/2019). Ahora usa el
  de la spec, con una nota; en modo `excel` y con `float_diameter_mm` explícito no cambia nada.
- **Fuentes de datos «A VERIFICAR» (Fase 19.8b)**: (1) la regla del tiro a punto fijo
  `BHP·0,9·{1,10; 1,20; 1,25; 1,40}/100` [t] que el libro Excel atribuye a Prado es la regla
  práctica de remolcadores del Cap. P. Zahalka (Association of Hanseatic Marine Underwriters,
  «Bollard Pull», «rough estimates»; `zahalkabollard`): se reatribuye en el motor, la nota del tiro
  por la hélice (con su traducción) y los capítulos 10 y 39. La constante 150 de `BPF = 150·P/v`
  se confirma en el Workbook (PDF p. 102, «Pulling power of trawlers») con `p` = potencia
  disponible para el arrastre (`0,75·k·(BHP o APN)`); el motor ya le pasa `P = 0,75·K·APN`, no el
  BHP, así que no cambia ningún número (sólo se anota que el Excel usa la APN también con hélice
  fija). (2) Portones de las redes de ITO 043/2022: 540 kg cada uno transcripto (PDF pp. 2 y 6;
  IAT 75/2023 da 530 kg), 4,08 m² de IAT 75/2023 p. 3, medidas 2,86 × 1,43 m supuestas dentro del
  alto máximo de 1,50 m de la Res. CFP 7/2018, art. 4 (largo ≥ 2,72 m, derivado). (3) Tangones:
  no hay fuente argentina del largo ni del ángulo; se mantienen los de EE. UU. (Knake et al. 1958)
  como supuestos y se agrega el rango de 20–30° de Gillett 2008 (FAO FTP 475, p. 19, citando a
  Vendeville 1990; `gillett2008`). (4) Portones Vónin: el peso por portón queda *derivado* de la
  noticia del Simoon (7,5 m² y 3000 kg por portón, encargados como un par; `vonin_simoon`); el
  área = largo × alto sigue supuesta. Tres entradas nuevas en `referencias.bib`.
- **Redes tangoneras del INIDEP publicadas (Fase 19.7c)**: una nueva lectura de las figs. 4 y 5
  de ITO 043/2022 mostró que el copo de dos caras (2 × 100 mallas de 60 mm = 12,0 m) se une al
  dorso más el vientre (12,12 y 12,22 m) y que los costados terminan antes del copo en un cabo de
  0,50 m (N y L). Los costados llevan ahora `aft_rope_m` (transcripto) y `netcheck` compara la
  circunferencia cuando los costados terminan en un cabo (aviso `codend_join` en lugar del error
  de empalme cara por cara). `inidep_ito043_tangonera_inidep` e `inidep_ito043_tangonera_empresa`
  cierran y pasan a publicadas. Su portón pasa a 4,08 m² (2,86 × 1,43 m; área de IAT 75/2023,
  proporción del portón genérico, supuesto) y su profundidad a 90 m (supuesto con fuente).
  `tools/catalog/build_nets.py` acepta datos extra por paño (`panel_extras`).
- **Error 422 «hace falta la profundidad de trabajo» (Fase 19.7a)**: al elegir un buque con una red
  del catálogo cuya fuente no da profundidad (INIDEP, SEAFDEC), la API respondía 422. Ahora usa la
  profundidad por familia, igual que sin buque, y lo anota en las suposiciones del caso. Además:
  con un buque que no es de la A-3 la separación de portones sale de Fridman (la regla «al metro»
  del libro daba valores sin sentido y NaN en el cable), y los buques con hélice sin KF de Fridman
  tabulado (paso variable sin tobera, p. ej. el Holmberg) se calculan como paso fijo con una nota,
  en lugar de responder 400. Prueba de regresión con todas las redes del catálogo y buques del
  libro, de la flota y de investigación.

### Agregado
- **Validación con redes de merluza (Fase 20.2)**: cinco redes de fondo nuevas de planos
  vectoriales del INIDEP (`tools/catalog/transcriptions_20.py`), cada valor con su cita: la
  VA-35,5/45 diseñada (IAT 101/2017, fig. 2) y construida (IAT 151/2018, fig. 1), publicadas; la
  Engel de 35,5 m de las campañas (IAT 101/2017, fig. 1; hilo y copo supuestos, empalmes malla a
  malla) y la red de 46,4 m del Beagle I original y modificada (IAT 045/2019, figs. 2 y 3), como
  borradores con la razón exacta. Traen 114 lances medidos, una media de campaña y seis
  simulaciones DynamiT (`measured`, `simulated`) con el portón de cada serie (`validation_doors`).
  Capítulo nuevo «Validación con redes de merluza» (ES y EN) con tablas en vivo del motor (modo
  corregido, métodos del libro sin cambios) frente a lo medido y a DynamiT, tolerancias declaradas
  (`fieldcheck.TOLERANCES`) y los casos fuera de rango a la vista; desvíos sistemáticos (la DP
  crece con el cable la mitad de rápido que la medida; AV de Suzuki fija) y una propuesta de
  calibración **no aplicada**. Módulo `trawlkit.fieldcheck`; entrada `DesignCase.measured_warp_m`
  (cable filado de un lance; `None` = tabla del libro, sin cambios); portón de la fuente con
  superficie y CL/CD publicados u hoja de polar (`catalog.door_from_params`); `catalog_case` calcula
  como paso fijo las hélices sin KF de Fridman (como la API). Catálogo: 22 redes publicadas y 13
  borradores; ocho referencias nuevas.
- **Portones grandes de fabricante (Fase 20.1)**: tablas de Thyborøn (25 hojas de datos, de fondo,
  semipelágicos y pelágicos: 645 tamaños de 0,82 a 21,34 m², con largo × alto cuando la hoja lo
  da), Polar (las 5 tablas distintas de sus 20 folletos, 180 tamaños de 1 a 20 m²) y Poly-Ice
  (J. Hinriksson: ovales de fondo y de media agua FL y FH, 41 tamaños hasta 14,2 m², con medidas),
  y cuatro tamaños más del Vónin Tornado (1, 2, 14 y 15 m², tabla reproducida por Fish Focus en
  2019). Mismo flujo que la 19.3/19.8a (`tools/components/sources.py`, YAML regenerados en
  `data/components/door/`: `thyboron.yaml`, `polar_doors.yaml` y `poly_ice.yaml`), polar del tipo
  como supuesta. Pesos con rango (MIN–MAX, «from–to»): valor medio *derivado* con el rango en la
  nota; NORMAL/HEAVY: el NORMAL; «Minimum weight»: el mínimo; «as requested»: sin peso. Las hojas
  repetidas se cargan una vez; filas con erratas y portones de alta relación de aspecto con el lado
  mayor impreso primero, con medidas *supuestas* y la nota. Catálogo de portones: 130 → 1000 ítems
  (componentes: 596 → 1466); el catálogo se lee con libyaml cuando está. Ahora eligen portón todos
  los buques de hasta 2600 hp (Holmberg, Oca Balda y el congelador de 2348 hp); el Angelescu
  (2855 hp) y el congelador de 4159 hp piden 31,5 y 45,9 m² de portón plano, más que cualquier
  tabla publicada (el mayor, 21,34 m²). La regla de superficie del libro no se cambia: su
  diagnóstico queda para una fase posterior (capítulo 34). Bibliografía: `thyboron_trawldoor`,
  `polyice_doors`, `fishfocus2019_tornado`, `netsystems_fishbuster`, `roth2017angelescu`;
  `polardoors` actualizada.
- **Ejercicios y laboratorio de langostino (Fase 20.3)**: cinco ejercicios nuevos del banco
  docente para el capítulo 26 (`data/teaching/exercises/26_langostino.yaml`, ES/EN, con datos por
  semilla y la semilla 0 de la red tangonera del INIDEP): abertura horizontal por triángulos
  semejantes con pie de gallo y cañas (`shrimp.wing_spread_m`), separación de portones por el
  equilibrio de la tijera de Roth (2016) corregido (`shrimp.tijera_balance`; la explicación dice
  por qué va sen α y no sen 2α), abertura vertical contra el límite de 1,5 m de la Res. CFP
  7/2018, largo del tangón y superposición de las redes (`multirig.outrigger_layout` y
  `boom_length_without_overlap_m`) y cable de remolque por la carga de rotura requerida
  (`warps.select_warp` sobre los cables 6x19 (9/9/1) del catálogo de componentes, con el factor
  de seguridad de los cables de 22 y 24 mm de los informes). Los corrige el motor con cinco
  solvers nuevos. Laboratorio guiado «Red langostinera de tangones» (`lab.langostino_tangones`):
  red `inidep_ito043_tangonera_inidep` con `ar_tangonero_1998`, velocidad de diseño, profundidad
  y tangones; compara DP, AH y AV con DynamiT (16,2 / 14,0 / 1,3 m). Sección «Ejercicios» en el
  capítulo 26 y unidad optativa en el capítulo 38 (ES/EN). Banco: 41 → 46 ejercicios; 6 → 7
  laboratorios. La prueba de hechos de los laboratorios usa el caso de partida de cada uno.
- **Tangoneras de IAT 27/2019 e IAT 75/2023 (Fase 19.8c)**: cuatro redes de langostino del INIDEP
  digitalizadas de planos vectoriales (`tools/catalog/transcriptions_198.py`), con su aparejo,
  portón y resultados de DynamiT: red Solimeno original (fig. 2) y modificada por el INIDEP
  (fig. 3) de IAT 27/2019 (portones de 4,20 × 1,30 m y 450 kg, tijera de 55 m, bridas de 4 m,
  5 flotadores, 140 kg de cadena, 100 m, 4 nudos) y redes propuesta y tradicional de Pesquera
  Deseado de IAT 75/2023 (portones de 4,08 m² y 530 kg, tijera de 70 m; medidas del portón y 90 m
  supuestos). La modificada cierra y se **publica**; quedan como borrador la original (cuerpo de
  11,20 m sobre copo de 6,00 m: el exceso de paño que señala el informe) y las dos de IAT 75 (el
  vientre se lee «26» mallas y su corte daría 46 y 66: A VERIFICAR). Los hilos que los informes no
  publican se suponen (A VERIFICAR). Validación en el capítulo 26 frente a DynamiT: AH dentro de
  ±10 % en IAT 75 y 28–30 % por debajo en IAT 27 (fuera de ±20 %); AV +5 a +37 %; resistencia de
  una red −1 a +19 %. La red propuesta se modela con los dos flotadores de 200 mm que recomienda
  el informe (sin flotación publicada, el libro le daba 52 boyas). `topology.SIDE_LENGTH_TOL` pasa
  de 0,25 a 0,30 (la red tradicional de IAT 75 tiene el cuerpo del vientre 25 % más corto que los
  costados). Catálogo: 26 → 30 redes.
- **Aberturas de redes camaroneras (Fase 19.7b)**: `DesignCase.opening_method` (`auto` por
  defecto, `book`, `shrimp`) y `shrimp_bridle_m`; módulo `trawlkit.rigging.shrimp`. Con tangones la
  separación de portones sale del equilibrio portón–tijera–red de Roth (2016, INIDEP IAT 72/2016)
  con la proyección corregida de su ec. (12) (la forma impresa da 40–65 m con los datos de ITO
  043; la corregida 13–19 m frente a 16,2 m de DynamiT); la AH, de la razón de triángulos
  semejantes con cañas cortas (3 m por defecto) y control de AH/DP = 0,72–0,88; la AV,
  0,04 × lima (0,03–0,07), con el límite de la Res. CFP 7/2018. Sin tijera (gemelo, o forzado con
  portones) AH = k·lima por familia (0,43 DynamiT del INIDEP; 0,70 camaroneras de EE. UU., Watson
  et al. 1984; 0,80 redes de lengüeta). Las notas muestran el método, los datos y los rangos de
  DynamiT (0,36–0,50 × lima) y medidos (portones a 0,74–0,77 × lima, IAT 94/2024). Las redes con
  portones (incluida la A-3), la pareja, la vara y el modo Excel no cambian. Red tangonera del
  INIDEP: DP 58,5 → 17,5 m, AH 29,8 → 14,4 m y AV 3,24 → 1,42 m frente a 16,2 / 14,0 / 1,3 m de
  DynamiT. Profundidad por defecto de 90 m (70–110 m) para las redes de langostino
  (`catalog.LANGOSTINO_DEPTH_M`: IC 68/2022, IAT 94/2024 y DynamiT a 100 m). El simulador usa las
  cañas cortas y sin patentes con el método de la tijera. Tabla de validación en el capítulo 26;
  parámetros en «Parámetros avanzados» de la app; 19 referencias nuevas del INIDEP y de la NOAA.
- **Redes de planos públicos (Fase 19.6)**: ocho redes del catálogo tailandés de la SEAFDEC (2016,
  TD/RES/141) leídas de cada plano con procedencia por valor (`tools/catalog/transcriptions_196.py`):
  camaroneras con tangón n.º 31, 33, 38 y 39 (75–150 hp, publicadas) y 35 (borrador), red de vara
  n.º 30 (165 hp, publicada) y redes de peces con portones n.º 21 y 22 (250 y 365 hp, borradores:
  copos unidos con malleros muy distintos). U1 derivado de la bocana de cada cara, Rtex del denier
  (n·den/9), eslora del buque del plano. Portón plano de madera de 30 × 15 pulgadas de la red de
  prueba de 16 pies de la NOAA (Fishery Facts 9) en el catálogo de componentes
  (`door_noaa_ff9_30x15in`, polar supuesta). Las redes de Bullis (1951) y de Fishery Facts 9 no
  se digitalizaron (alas cosidas a lo largo del cuerpo; hilo de algodón sin conversión a Rtex
  citable) y las tangoneras del INIDEP siguen como borrador tras releer la fig. 5; el registro
  está en `docs/catalogo_fuentes.md`. El capítulo 33 simula sólo las redes publicadas.
- **Tangones, gemelo y vara (Fase 19.5)**: `rig` acepta `outrigger` (dos redes desde los tangones,
  cada una con su par de portones y un cable con tijera), `twin` (dos redes, portones afuera y
  muerto central) y `beam` (vara sin portones, una o dos). Nueva etapa `RigStage`
  (`result.multirig`, `trawlkit.rigging.multirig`): suma redes, portones, cables, tijeras, muerto
  y componentes de la vara (vara y patines por la ec. 1 y tren y cadenas por metro de la tabla 9 de
  Rijnsdorp et al. 2020, WMR C056/20), el rozamiento con el fondo de todo el arte y el ancho
  barrido (con tangones, de portón exterior a portón exterior con la punta del tangón a $L\cos\theta$
  de la crujía); cada cable se dimensiona con lo que remolca. Valores por defecto sólo de fuentes:
  tangón de 24 pies a 20° (Knake et al. 1958), tijera de 70 m de 22 mm (INIDEP ITO 043/2022),
  muerto de 1,5 portones (Seafish, regla práctica) con el trineo de Bullis y Floyd (1972), dos
  varas y su ancho por kW (Eigaard et al. 2016), vara, patines y cadenas por clase de buque
  (C056/20); control del portón por pie de relinga de Watson et al. (1984) y de los límites de la
  Res. CFP 7/2018 (portones y abertura vertical ≤ 1,5 m, eslora ≤ 40 m, ≤ 2000 hp) con tangones.
  Nuevas claves del resumen (`n_nets`, `swept_width_m`, `door_spread_total_m`, `net_spread_m`,
  `total_drag_*kn_kgf`, `net_total_*kn_kgf`…), lista de materiales con redes, portones, tijeras,
  muerto, varas, patines y cadenas, esquema en planta del aparejo (`trawlkit.drawing.rig_plan_svg`,
  también en la lámina técnica) y simulación de una red con sus puntos de remolque fijos (la vara
  fija las puntas de ala en sus extremos) replicada en la vista 3D. Los portones y la pareja no
  cambian. Redes nuevas del catálogo (borradores): las tangoneras de langostino del INIDEP
  (ITO 043/2022, figs. 4 y 5) y la red de vara para camarón n.º 03 de la SEAFDEC (2016); las
  redes de 4 paneles cuyos costados no coinciden estación por estación se reparten por largo
  estirado (`trawlkit.topology`). `catalog_case` toma buque de la flota y portón del catálogo
  (`design.vessel_id`, `design.door_id`) y los parámetros del aparejo de la red. API:
  `POST /simulate` acepta `params`. App: selector de aparejo en el panel del caso y en el modo
  guiado, filtro del catálogo por los aparejos nuevos, parámetros en unidades imperiales,
  español e inglés. Capítulo nuevo 26 (`docs/26_aparejos_dobles_y_vara.md`) con un caso argentino (red del
  INIDEP en el tangonero típico, frente a DynamiT), un caso gemelo y uno de vara contrastado con
  Depestele et al. (2016).
- **Portones en profundidad (Fase 19.3)**: biblioteca de polares medidas
  (`data/door_polars.yaml`, `trawlkit.rigging.polars`): las 26 hojas de datos del tanque de flujo
  de Seafish/IFREMER/DIFTA 1993 (`sfia1993`, verificadas contra la imagen de cada página) y las
  tablas del Thyborøn 15 VF y del Grilli Fly de Mellibovsky et al. (2018), con fuente, página y
  condiciones de ensayo; `polar_for_type` da una polar por tipo (plano, en V, oval, cambado,
  multiperfil, pelágico de alta relación de aspecto). Las polares plana y oval del libro Excel
  son las hojas «Flat Wooden» y «Morgère Polyvalent Ovale» de Seafish (citadas como fuente
  primaria); los portones genéricos en V y Süberkrüb del catálogo pasan a polares medidas (antes,
  la plana escalada y la oval). Portones de fabricante: Vónin Storm 2, Tornado y Twister
  (superficie y peso) y Morgère OvalFoil, PolyFoil y PFPE (superficie; peso «sur demande», vacío
  y con aviso), con la polar del tipo marcada como supuesta; el catálogo pasa a 563 ítems. En
  modo corregido la polar se interpola y se extrapola hasta 5° con aviso. Elección de portones
  (`trawlkit.door_selection`, `POST /doors/select`, también sin conexión, y «Elegir portón» en
  Componentes): superficie equivalente $A_2 = A_1 C_{L1}/C_{L2}$ + 10 % (Seafish), peso contra el
  *Fisherman's Workbook*, ángulo de ataque recomendado y patas de gallo de 1–1,5 L; el armado con
  componentes elige sus portones candidatos con la misma regla. `GET /catalog/door-polars`. En la
  simulación con portones acoplados, polar dinámica por defecto (`Scenario.dynamic_door_polar`):
  el ángulo de ataque sale de la forma resuelta (método simplificado de Seafish, App. III-13) y
  el $C_L$/$C_D$ se leen de la polar completa; en la A-3 a 3 kn el portón pasa de 32° a 35,4° y
  la separación de portones de 46,6 a 44,3 m. Capítulos 15 y 22 y la página de la app.
- **Más componentes (Fase 19.2)**: el catálogo pasa de 290 a 505 ítems con fuente por dato:
  Hampidjan (paños de PE, PA y HMPE, cables, cabos con alargamiento, cadenas, boyas y grilletes,
  verificados contra la imagen de cada página), Garware (hilos torcidos como borrador, cabos),
  Bridon-Bekaert, Gunnebo y Crosby. Nuevo tipo de componente `shackle` (grillete). Con filtros de
  marca o región, la lima y el burlón se eligen del catálogo; la cadena del burlón (`chain_id`)
  da metros y peso en el agua. La lista de materiales suma los grilletes (cantidad supuesta,
  opcionales: sin precio no dejan incompleto el costo). Lista de precios propia que se importa y
  exporta (CSV/XLSX, `POST /prices/parse` y `/prices/export`, también sin conexión) y se guarda en
  el proyecto. Capítulo 34 actualizado.
- **Buques y flota argentina (Fase 19.4)**: `Vessel` suma campos opcionales de casco, motor,
  hélice (diámetro, paso, palas, tobera, tiro medido), maniobra (pórticos, guinche, tambor, cable),
  tipo de buque, región, puerto, fuentes, procedencia y estado; los YAML existentes cargan igual.
  Catálogo `data/vessels/*.yaml` con tipos de la flota (medias publicadas de rada o ría, costeros,
  fresqueros, congeladores y tangoneros) y buques con características publicadas (Holmberg,
  Cánepa, Angelescu, Mar Argentino; Oca Balda y San Severo provisorios), cada valor con su fuente;
  `GET /catalog/vessels` filtra por tipo, región y estado. Tiro por la hélice
  (`trawlkit.propulsion`, Wärtsilä y disco actuador) sólo cuando el buque trae el diámetro de la
  hélice: columna extra en la tabla de potencia y ventana `propeller_model`, sin cambiar el caso
  del libro. Controles del guinche (capacidad del tambor, tiro frente a la tensión del cable, 80 %
  del tiro a punto fijo, 1/3 de la rotura) y pórticos del buque en la geometría. «Mi buque» en el
  modo guiado y en el experto (imperial o métrico, se envía en métrico). Capítulo 39 «La flota
  argentina». Los factores de Prado del libro quedan marcados A VERIFICAR (no están en el texto del
  Workbook).
- **Física de materiales (Fase 19.1)**: tabla de materiales con fuente por dato
  (`data/materials.yaml`, `trawlkit.materials.material_table()`): densidad, peso en el agua,
  tenacidad seca y húmeda, pérdida por nudo, alargamiento y rigidez de PA, PES, PE, PP, HMPE,
  cable de acero (módulo efectivo de 6x19 con alma de fibra o de acero), cabo combinado y cadena.
  La simulación usa la densidad y la rigidez de cada paño según su material (antes trataba todo
  paño como poliamida: el PE y el PP pesaban de más) y la rigidez de cabos y cable según material y
  diámetro (el cable era unas dos veces más rígido de lo que dan las fuentes). Componentes con
  `elongation_pct` y `ea_kn` opcionales y controles nuevos en el validador. En modo corregido el
  resumen suma la tensión de cada cable a la velocidad de diseño, su estiramiento elástico y su
  coeficiente de seguridad. Las redes de PE del catálogo simulan con más abertura vertical; la A-3
  (PA) no cambia. Sección de materiales en el capítulo 12. Los datos sin fuente publicada quedan
  «A VERIFICAR».
- **Libro completo en inglés (Fase 18.5)**: `docs/en/`, con los mismos capítulos y archivos que
  el libro en español, publicado en `/trawl-design-lab/en/`. Las celdas ejecutan el mismo código:
  las tablas y avisos del motor, los números (punto decimal) y los ejercicios salen en inglés
  (`docs/_lang.py`). Glosario español → inglés de la terminología FAO (`docs/en/glossary.md`).
  Cada página tiene un botón «English / Español» al mismo capítulo en el otro libro. La compilación
  del libro inglés corre con `-W` en el flujo de Docs, y una prueba exige que cada capítulo tenga su
  par. README en inglés con enlaces al libro en inglés.

### Corregido
- Capítulo 21: la abertura vertical por resolución (1,96 / 1,70 / 1,64 m) estaba desactualizada.
- **Accesibilidad (Fase 18.4)**: pruebas con axe (WCAG 2.1 A/AA) sobre todos los modos y
  pestañas, en los dos temas y los dos idiomas, más los resultados calculados y el panel del
  laboratorio; pruebas de recorrido sólo con teclado del modo guiado y de un ejercicio del aula.
  Correcciones: la tabla de procedencia (con scroll propio) se puede enfocar; la revisión de una
  entrega toma el foco, se cierra con Esc y devuelve el foco; el panel del laboratorio lleva el
  foco al título del paso nuevo. Sección «Accesibilidad» en `docs/web.md`.
- **App en inglés y en unidades imperiales (Fase 18.3)**: selector ES/EN y Métrico/Imperial en
  la cabecera (se recuerdan; el idioma inicial sale del navegador). Catálogos propios sin
  dependencias (`web/src/i18n/`), con el inglés tipado contra el español: falta una clave y el
  `typecheck` falla. Todos los modos, pestañas, el modo guiado, el aula y los laboratorios en
  inglés; la app pide a la API (y al motor del teléfono) con `lang=en`, así notas, avisos,
  ejercicios e informes llegan en el mismo idioma. Números con punto o coma según el idioma.
  Imperial sólo para mostrar e ingresar (pies, pulgadas, libras, lbf, galones; las mallas siguen
  en mm con la pulgada entre paréntesis): lo que se guarda y se manda al motor sigue en métrico.
  Las respuestas de opción múltiple de los laboratorios se guardan por `id` y se corrigen en
  cualquier idioma. Pruebas Vitest en inglés e imperial por área y E2E en inglés.
- **Motor, informes y banco docente en inglés (Fase 18.1)**: `trawlkit.i18n` (el texto en
  español es la clave; catálogos `data/i18n/en/*.yaml`, idioma por pedido con `ContextVar` y
  números con punto o coma según el idioma). La API lee `?lang=en` o `Accept-Language` y responde
  con `Content-Language`; el motor sin conexión acepta el mismo `lang`; la CLI suma `--lang en`
  global. Salen en inglés las notas y avisos del motor, la construcción, la economía, los
  sensores, la simulación, los errores de la API y del aula, la ayuda de `/params`, los informes
  HTML, PDF y XLSX, la guía de construcción, la lámina del plano, los lotes y la guía de
  ejercicios. Los ejercicios y laboratorios tienen su versión en inglés y las opciones de las
  preguntas tienen `id` estable, así una entrega se corrige en cualquier idioma. Las salidas en
  español no cambian. Pruebas de catálogo completo (todo texto marcado tiene traducción y los
  mismos campos) y de informes sin palabras españolas; paridad en Pyodide con `lang=en`. Los
  nombres de redes, buques y portones siguen siendo datos y no se traducen.
- **Todo el cálculo sin conexión (Fase 18.2)**: el motor del teléfono atiende también la
  simulación (forma, lance progresivo, explorador, selectividad, incertidumbre y calibración),
  los planos SVG, el informe HTML y XLSX, los registros de sensores y los catálogos de
  ensuciamiento y especies, con guardas de costo propias del teléfono. «Cancelar» corta una
  simulación (también detiene el motor local). Sólo los PDF, el refinamiento con scipy y el aula
  siguen necesitando servidor. Paridad en Pyodide con tolerancia propia para la simulación.
- Libro: capítulo 38 **«Guía para docentes»** (nueva parte «Docencia»): cómo usar la práctica
  libre, los laboratorios y el aula en clase, el banco por capítulo y nivel, cómo se corrige,
  una planificación de 16 semanas para tecnicatura y grado, ejemplos de parcial con datos por
  alumno y de trabajo práctico con rúbrica, privacidad y cómo sumar ejercicios. web.md, utn.md,
  intro, README es/en y hoja de ruta con la fase 17.
- App web, modo **«Aula UTN»** (Fase 17.3): práctica libre con el banco de ejercicios (filtros
  por capítulo y nivel, datos nuevos o los del libro, pistas, corrección por respuesta y
  explicación; sin cuenta y sin conexión) y laboratorios guiados en un panel sobre el modo
  experto que lleva a la pestaña de cada paso, comprueba el caso abierto y corrige las
  preguntas. Aula del curso, en línea: ingreso y alta con código; el alumno ve sus tareas con sus
  propios datos, entrega ejercicios y laboratorios y recibe la corrección según la política de la
  tarea; el docente crea cursos y tareas eligiendo del banco, ve la planilla de notas, revisa
  entregas con nota y comentario, resetea contraseñas y descarga notas (Excel) y enunciados o
  clave por alumno (PDF); la administración genera invitaciones. Pruebas Vitest y E2E (la API
  de las E2E arranca con el aula sobre SQLite); capturas nuevas.
- **Aula UTN en el servidor (Fase 17.2)**: `trawlkit.classroom` y rutas `/classroom`. Cuentas sin
  correo (usuario, nombre o legajo y contraseña con scrypt), alumnos que se registran con el
  código del curso y docentes con un código de invitación del administrador; sesión con token
  *bearer* y bloqueo tras diez intentos fallidos. Cursos, alumnos (reseteo de contraseña por el
  docente), tareas con ejercicios y laboratorios del banco, datos propios por alumno (semilla
  derivada con un secreto de la base), intentos, apertura y cierre, devolución inmediata o al
  cierre; corrección siempre en el servidor; planilla de notas (JSON, XLSX, CSV), revisión del
  docente con nota y comentario, y guía imprimible de enunciados o clave por alumno.
  Postgres (Neon) con `DATABASE_URL`, SQLite en desarrollo; sin base, el aula responde 503 y lo
  demás sigue igual. Extra `classroom`; `trawlkit classroom migrate|create-admin|invite`.
- **Modo docente, banco de ejercicios y laboratorios (Fase 17.1)**: `trawlkit.teaching`. Más de
  40 ejercicios de los capítulos 10 a 37 en tres niveles (básico, intermedio, avanzado), con
  datos que varían por semilla (la 0 son los del libro) y respuestas que calcula el mismo motor;
  corrección con tolerancia por respuesta, números con coma o punto y aviso de unidades.
  Laboratorios guiados sobre la app (paño y resistencia, buque y velocidad, portones,
  profundidad, una red a la medida del buque, del plano al taller) que se comprueban con hechos
  del motor sobre el caso del alumno. `GET /teaching/exercises`, `/teaching/labs`,
  `POST /teaching/grade` y `/teaching/labs/check`, también sin conexión;
  `trawlkit exercises list|show|solve|sheet` (guía imprimible de enunciados o clave en HTML o
  PDF). Libro: sección «Ejercicios» al final de los capítulos de teoría y aplicaciones.
- **Economía de la operación (Fase 16)**: `trawlkit.economics`. Por velocidad de arrastre,
  gasoil y lubricante (arrastre con la resistencia del motor, navegación y maniobras), captura
  proporcional al área barrida por hora, ingreso (captura × precio en playa o mezcla de
  especies), tripulación «a la parte» (antes o después de los gastos compartidos) o a jornal,
  amortización y reparación de la red y el aparejo (del costo cargado o de la lista de
  materiales con precios), gastos de la marea y fijos anuales; margen, costo por kg, precio de
  equilibrio, la velocidad de mayor margen, la de menor costo por kg y la de menos gasoil por
  kg, y el año. Sin precios no se inventan: los rubros sin dato quedan fuera y se avisan.
  `POST /economics` y `/economics/compare` (ahorro anual y repago del armado), también sin
  conexión; `trawlkit economics`; en los lotes de flota, gasoil, captura, costo por kg y margen
  por buque.
- App web, pestaña **«Economía»**: datos de la operación (precios en blanco, guardados en el
  navegador), resumen a la velocidad de mayor margen, curva de ingreso, costo y margen con la
  franja remolcable, tabla por velocidad, reparto del costo y comparación con otra red del
  catálogo (ahorro y repago); «Sumar la economía de la marea» en Lotes y flota; en el modo
  guiado, «¿Cuánto deja la marea?». Libro: capítulo 37 «Economía de la operación».
- **Guía de construcción (Fase 15)**: `trawlkit.construction` pasa del diseño al taller. Hoja de
  corte por paño (mallas, piezas, el ciclo de cada corte explicado, rectángulo de paño y
  desperdicio; las alas se cortan de a pares encastradas), paño a comprar por calidad, uniones
  paso a paso con la regla de toma cuando cambia la cantidad de mallas, montaje en relingas
  (coeficiente de armado y mallas por metro, con aviso si el cabo es más largo que el paño),
  posición de las boyas, zonas de lastre y cortes de cabos, cables y cadenas con sobrante por
  gaza. Salidas: `trawlkit build-guide` (PDF, HTML, XLSX, JSON), `POST /design/construction` y
  `/design/construction/export` (también sin conexión, salvo el PDF) y una sección
  «Construcción y materiales» en el informe del caso, con la lista de materiales.
- App web, pestaña **«Construcción»**: hoja de corte con casillas por pieza, armado paso a paso
  (una unión por vez en letra grande, «Hecho, siguiente →» y el plano con los dos paños
  resaltados), montaje en relingas con la línea de boyas y el lastre, cortes de cabos con el
  sobrante por gaza ajustable, avance del taller guardado en el navegador y descargas (PDF, XLSX,
  imprimir). En el modo guiado, «¿Cómo la armo? Guía para el taller». Funciona sin conexión salvo
  el PDF.
- Libro: capítulo 36 «Del diseño al taller: guía de construcción» (ciclos de corte, tomas,
  coeficiente de armado, boyas, lastre y cortes; la guía de todo el catálogo) y referencia Klust
  (1982), verificada.
- DOI de Zenodo (10.5281/zenodo.23657981, todas las versiones) en el README, `CITATION.cff`, la
  página «Cómo citar» y la introducción del libro.

## [1.1.0] - 2026-10-26

Primera versión publicada en PyPI y archivada en Zenodo.

### Agregado
- App web, **modo guiado** (por defecto): asistente en 4 pasos (buque, red, operación, resultado)
  con diagnóstico por semáforos en lenguaje llano a la velocidad elegida (potencia, velocidad
  máxima, cable, boca y área barrida) y enlaces al libro. El **modo experto** es la interfaz
  completa; el conmutador se recuerda.
- Proyectos: guardar/abrir en el navegador, exportar/importar `.trawl.json`, caso nuevo.
- Deshacer/rehacer del caso (botones y atajos de teclado).
- Ayuda contextual «?» con unidad, rango habitual y capítulo del libro; avisos fuera de rango.
- **Diseño interactivo**: plano editable (arrastre de alto y bordes, teclado, inspector del panel)
  con recálculo en vivo, impacto frente a la red de base y contorno original superpuesto.
- `POST /design/layout`: disposición 2D de la red por plano (la geometría de la lámina) en JSON.
- **Vista 3D** de la forma simulada (three.js): paño coloreado por la tensión del hilo, aparejo,
  boyas, vistas estándar y descarga PNG.
- `tools/export_openapi.py` y un test que verifica que `web/openapi.json` esté al día.
- **Simulador realista (Fase 11.1)**: captura en el copo (volumen por densidad aparente, flujo
  bloqueado y presión ½ρC_pv² sobre el copo, O'Neill y O'Donoghue 1997), catálogo de tipos de
  fondo con rango de rozamiento (`data/seabed.yaml`, A VERIFICAR), portones acoplados (polar
  C_L/C_D, peso y cable de remolque hasta el buque) y lance progresivo (`trawlkit.sim.haul`,
  `POST /simulate/haul`, `GET /catalog/seabeds`). La separación de portones de la FAO A-3 a 3 kn
  pasa de 32,5 m (regla del motor) a 46,8 m frente a 51,4 m de DynamiT.
- Motor: parámetro `seabed` que suma el rozamiento del tren y de los portones a la demanda.
- **Simulador realista (Fase 11.2), explorador animado**:
  - ensuciamiento por zona (`data/fouling.yaml`, A VERIFICAR, a partir de Swift et al. 2006 y
    Bi et al. 2015);
  - corriente a lo largo del rumbo, largo de cable filado y duración del lance;
  - salidas de energía (potencia de remolque, L/h, L/kg, L/km²) y huella (anchos y áreas barrida
    y en contacto, penetración; BENTHIS);
  - `trawlkit.sim.explore`, `POST /simulate/explore` y `GET /catalog/fouling`;
  - en la web, el «Explorador animado»: animación 3D del aparejo completo, línea de tiempo,
    tablero sincronizado, gráficos con cursor y exportación PNG/WebM;
  - capítulo 23 «Mar real y condiciones en funcionamiento».
- **Zoom por malla y selectividad (Fase 11.3)**:
  - orientación de la malla por paño (`Panel.mesh_orientation`: rombo, T90, cuadrada) en el motor
    empírico, el plano a escala real y el simulador, con rigidez de apertura de la malla (bisagras
    en los nudos, Sala et al. 2007) que distingue T90 del rombo;
  - estado de cada malla en la simulación (`trawlkit.sim.meshstate`: ángulo, patas, luz, área
    libre, captura) y parche de mallas exacto para el zoom;
  - `trawlkit.selectivity`: prueba de paso geométrica tipo FISHSELECT (Herrmann et al. 2009),
    curva de retención con L25/L50/L75, SR y SF, catálogo de especies (`data/species.yaml`,
    A VERIFICAR) y `codend_variant` para rehacer el copo en otra orientación o mallero;
  - `POST /simulate/selectivity`, `GET /catalog/species` y especies en `/simulate/explore`;
  - en la web, la vista «Mallas y selectividad» (tabla, curvas, mapa 3D y zoom por malla), la
    orientación en el inspector del panel y L50/SR en el explorador;
  - capítulo 24 «Zoom por malla y selectividad».
- **Incertidumbre y calibración (Fase 11.4)**:
  - `trawlkit.sim.uncertainty`: Monte Carlo con hipercubo latino (C_N, C_T, rozamientos según el
    fondo, polar del portón, captura), P10/P50/P90 y sensibilidad de Spearman;
  - `trawlkit.sim.calibration`: Levenberg–Marquardt acotado contra observaciones o DynamiT;
  - `trawlkit.sensors`: importador genérico de registros de sensores en CSV (nombres y unidades
    en español o inglés), tramos estacionarios y observaciones; registro de ejemplo sintético;
  - `Scenario.door_cl_factor` / `door_cd_factor`;
  - `POST /simulate/uncertainty`, `POST /simulate/calibrate`, `POST /sensors/parse`,
    `GET /sensors/example` y la guarda `TRAWLKIT_MAX_BATCH_SECONDS`;
  - en la web, la vista «Incertidumbre y calibración» (bandas, tornado, carga del CSV y ajuste);
  - capítulo 25 «Incertidumbre, calibración y datos de sensores».
- **Catálogo de redes FAO (Fase 12)**:
  - procedencia por valor (`NetSpec.provenance`, `trawlkit.provenance`): documento, página,
    figura y tipo (Excel, transcripto, derivado, supuesto) de cada número de la red;
  - validador de consistencia `trawlkit.netcheck`: empalmes (error por encima de 20 %: los
    planos fruncen hasta 18 %), bocana, costuras laterales, cortes contra mallas
    (`netting.cut_code_ratio`), costados de las redes de 4 paneles y datos;
  - 16 redes digitalizadas (`data/nets/`, `tools/catalog/`), 13 publicadas y 3 borradores:
    *Fisherman's Workbook*, BOBP/WP/10, /13 y /20 (fondo de gran abertura, uno y dos barcos) y
    Schärfe 1983 (pelágicas de 4 paneles, con las aberturas medidas en el mar);
  - motor generalizado: dimensiones genéricas para redes sin la estructura de la A-3 o con los
    largos de relinga del plano (`trawlkit.topology`), arrastre de **pareja**
    (`DesignCase.rig`, `pair_wing_spread_m`; sin portones, tiro de dos buques), redes de
    **4 paneles** (red equivalente de 2 paneles; costados en la disposición, la lámina y la escala
    real), redes **pelágicas** (sin fondo en el simulador, rozamiento nulo) y separación de
    portones de Fridman (`door_spread_rule`);
  - `trawlkit.catalog.catalog_case`: caso de diseño de cada red con su buque, portón y
    profundidad; lo usan `trawlkit run <red>` y `POST /design` sin buque ni portón;
  - API: `GET /catalog/nets` con familia, aparejo, potencia, estado, fuente, validador y
    cobertura (`?status=`); `GET /catalog/nets/{id}/provenance` y `/check`; `/health` informa
    `nets_failed`;
  - web: pestaña «Catálogo FAO» (filtros, procedencia valor por valor, validador, «Usar esta
    red») y, en el modo guiado, redes filtradas por la potencia del buque;
  - capítulo 33 «Catálogo de redes FAO», con la comparación del motor y el simulador entre sí y
    con las aberturas medidas por Schärfe.
- **Catálogo de componentes (Fase 13.1)**:
  - `trawlkit.components`: paño e hilo, cables de acero, cabos, portones, boyas y cadenas, con
    marca, región, genérico equivalente, estado, precio orientativo opcional y procedencia por
    valor;
  - 290 ítems (`data/components/`, `tools/components/`):
    - genéricos ajustados a las tablas del FAO *Fisherman's Workbook* (hilos, cabos, cables,
      boyas, cadenas y portones por potencia);
    - datos puntuales de Garware, Bridon-Bekaert y PFEIFER;
    - puertas de la flota camaronera colombiana (FAO REBYC);
    - los catálogos del libro Excel de la A-3;
  - validador físico de cada ítem (peso, rotura, tenacidad, flotación, polar);
  - API: `GET /catalog/components[/{kind}[/{id}]]` con filtros y `POST /components/check`.
- **Motor y optimizador con componentes (Fase 13.2)**:
  - `DesignCase` acepta componentes del catálogo: `warp_id`, `float_id`, `twine_id` (hilo de
    todos los paños salvo el copo), `chain_id` y filtros de la selección automática
    (`component_brands`, `component_region`, `generic_only`); sin ellos, la A-3 no cambia;
  - portones del catálogo de componentes por id en la API; en modo corregido, la polar del portón
    se interpola entre ángulos vecinos (en modo Excel el ángulo sigue debiendo estar en la polar);
  - `trawlkit.cost.bill_of_materials`: lista de materiales con cantidades y costo orientativo por
    moneda; un precio faltante se informa, nunca se toma como cero;
  - `trawlkit.optimize.optimise_components`: elige portón, cable, boyas e hilo del catálogo
    filtrado por mínima resistencia, mínimo R_T/AH o mínimo costo, con las restricciones de tiro,
    red abierta, cable, portón, profundidad de las boyas y rotura del hilo, y da alternativas
    (una genérica si el mejor armado lleva marcas);
  - API: `POST /design/bom` y `POST /optimize/components`; `params` admite booleanos en los
    campos booleanos.
- **Acceso: web, aportes y uso sin conexión (Fase 13.3)**:
  - pestaña «Componentes»: catálogo con filtros y ficha (procedencia, validador, genérico
    equivalente, «Usar en el caso»), lista de materiales con precios del usuario (CSV e
    impresión/PDF), «Armar con el catálogo» y aportes de usuarios (validados, guardados en el
    navegador como «aporte, sin verificar», exportables y proponibles como *issue* con la
    plantilla `.github/ISSUE_TEMPLATE/componente.yml`);
  - API: `components` (aportes en línea, sólo para ese pedido) en `/design`, `/design/bom` y
    `/optimize/components`; una red del catálogo FAO con un portón elegido conserva su buque;
  - PWA instalable (`vite-plugin-pwa`) y motor sin conexión: Pyodide 0.29.5 con la *wheel* de
    trawlkit en un *Web Worker* (`trawlkit.api.offline`, las mismas rutas que la API), descargado
    con «Preparar uso sin conexión»; prueba de paridad en Node contra CPython y e2e sin red;
  - modo de bajo consumo de datos (sin vistas 3D ni simulación);
  - pint se carga al primer uso de `trawlkit.ureg`/`trawlkit.Q_` (el motor no lo necesita);
  - capítulo 34 «Componentes: catálogos, equivalencias y costo».
- **Carga masiva, lotes y proyección de redes a buques (Fase 14.1)**:
  - `trawlkit.batch`: lectura de planillas CSV y XLSX de flotas, redes (paneles) y casos, con
    nombres de columna en español o inglés, unidades convertibles (kW, ft, m/s…), coma decimal y
    observaciones por fila y columna sin abortar el lote; plantillas con hoja de ayuda;
  - redes desde planilla, validadas con `netcheck` (con errores quedan como borrador); la A-3
    exportada a planilla y releída da el mismo resultado;
  - `project_net`: proyección de una red a otro buque (escala por semejanza de potencia
    s₀ = √(P/P_diseño), la mayor escala factible entre 0,7·s₀ y 1,3·s₀ a la velocidad del buque o
    entre 2 y 4 kn, portón escalado y armado del catálogo de componentes);
  - lotes de flota × red, de casos (cualquier parámetro de `GET /params` como columna) y de
    redes; exportación CSV y XLSX (resumen, materiales, redes escaladas) e informe HTML/PDF con
    una ficha por buque;
  - CLI `trawlkit batch` (y `--template`); API `/batch/parse`, `/batch/run`, `/batch/export`,
    `/batch/template`, también en el motor sin conexión (salvo el PDF).
- **Lotes en la web, sin conexión e informe (Fase 14.2)**:
  - pestaña «Lotes y flota»: plantillas, carga de CSV/XLSX, vista previa editable de la flota,
    cálculo por tramos con avance y cancelación, resultados con semáforos y filtro, «Abrir este
    caso» (red escalada, buque y portón del lote en línea) y descargas XLSX, CSV, PDF e
    impresión; el último lote queda en IndexedDB; enlace desde el modo guiado;
  - el motor sin conexión calcula lotes y escribe planillas: openpyxl y et_xmlfile viajan con la
    wheel (`tools/offline_bundle.py`), y las respuestas binarias pasan por el *worker*;
  - informe del lote en HTML/PDF con una ficha por buque y su lámina;
  - capítulo 35 «Flotas, lotes y proyección de redes».
- Cables: si ningún cable del catálogo alcanza la carga de rotura, se elige el más grueso con la
  nota `warp_undersized` (antes, error).
- Web: vista «Lance progresivo» con gráficos contra la captura y 3D por paso (tensión o contacto
  con el fondo); tipo de fondo y captura esperada en el modo guiado.
- `/health` informa la huella de rutas (`contract`) y el commit desplegado; la app avisa «API
  desactualizada» si la API en línea es de otra versión, y un 404 de ruta lo explica. El flujo
  «Docs» comprueba la API en línea al terminar (`tools/check_api_contract.py`).

- Libro: capítulo 22 «Simulación con captura, fondo y portones acoplados», con el panorama de
  simuladores del mercado; 7 referencias nuevas (6 verificadas en Crossref).
- **Documentación, identidad UTN**: README en castellano e inglés reescritos (banner, capturas,
  capacidades, arquitectura, cadena de cálculo, indicadores, hoja de ruta) y sección «Nacido en la
  UTN» con las tres Facultades Regionales de Ingeniería Pesquera (FRTDF, FRCh y FRMDP); página
  `docs/utn.md` del libro, el emblema como logo del libro y el pie de la app con las tres Facultades.
  El emblema es un dibujo propio, no un logo oficial.
- Figuras SVG con tema claro y oscuro (`tools/make_figures.py`, `docs/_static/img/`): emblema,
  banner, arquitectura, cadena de cálculo, fases y flujo de flota, en castellano e inglés.
- Indicadores del README calculados del código y los datos (`tools/readme_stats.py`, con
  `--check`); `tests/test_readme.py` verifica que estén al día y que las imágenes tengan URL
  absoluta (PyPI).
- Capturas de la app regeneradas con `npm run screenshots` (12 vistas: modo guiado, experto,
  diseño interactivo, 3D, selectividad, optimizar, catálogo, componentes, lotes, teléfono y sin
  conexión).
- `CITATION.cff` y `.zenodo.json`: afiliación (UTN, Facultad Regional Tierra del Fuego) y palabras
  clave de Ingeniería Pesquera.
- Libro: introducción con todas las partes (capítulos 22 a 25 y 33 a 35), módulos nuevos en
  `docs/motor.md` y el motor sin conexión en `docs/despliegue.md`.

### Corregido
- Libro: las tablas generadas desde código en los capítulos 22 y 23 salían como texto (MyST-NB
  no renderiza tablas Markdown en las salidas); ahora son tablas HTML.
- La API de Render quedaba sin redesplegar (404 en `/simulate/haul`, `/catalog/seabeds` y
  `/design/layout`): se quitó el `buildFilter` del Blueprint.

## [1.0.0] - 2026-10-19

Primera versión pública: paquete en PyPI, DOI en Zenodo y metadatos de cita (`CITATION.cff`).

### Agregado
- Publicación: `CITATION.cff`, `.zenodo.json`, este registro, workflow `release.yml`
  (PyPI con *Trusted Publishing* al publicar un release `v*`) y página "Cómo citar" en el libro.
- Versión única en `trawlkit.__version__` (pyproject dinámico), con test de coherencia con la web.

## [0.1.0] - 2026-10-18

Desarrollo inicial (fases 0 a 7), sin publicar en PyPI.

### Agregado
- **Datos** (fase 1): modelo FAO A-3 del Excel extraído a YAML/CSV abiertos, valores de referencia
  (1025 claves) y mapa de fórmulas.
- **Motor** `trawlkit` (fase 2): paños, mecánica de la red, dimensiones, potencia (5 métodos),
  resistencia (13 métodos), portones, bridas, abertura, flotación, lastre, cables y ventana de velocidad;
  modos `excel` (idéntico al libro) y `corrected` (por defecto) con 26 erratas registradas.
- **Informes y planos** (fase 3): HTML, PDF y XLSX; lámina A3 y vista a escala real en SVG.
- **API y aplicación web** (fase 4): FastAPI y React (resumen, gráficos, editor de paneles, plano,
  comparación, descargas, erratas).
- **Libro** (fase 5): Jupyter Book con capítulos de teoría, caso Canal Beagle, validación contra el
  Excel y DynamiT, y bibliografía.
- **Optimización** (fase 6): escalado de redes, búsqueda en malla, frente de Pareto y evolución
  diferencial con búsqueda local.
- **Simulación** (fase 7): forma de la red por elementos triangulares y relajación dinámica (FIRE).
- **Vista previa en línea**: API en Render (Docker) y aplicación en GitHub Pages.

### Corregido
- Resistencia del cable con el ángulo de ataque real, peso de la red por número de paños y par de
  portones en la demanda total del aparejo.

[Sin publicar]: https://github.com/arielgiamportone/trawl-design-lab/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/arielgiamportone/trawl-design-lab/releases/tag/v1.0.0
[0.1.0]: https://github.com/arielgiamportone/trawl-design-lab/commits/0a283a2
