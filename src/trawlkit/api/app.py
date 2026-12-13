"""Aplicación FastAPI: catálogos, cálculo de casos, planos e informes."""

from __future__ import annotations

import os
import tempfile
import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from trawlkit import __version__
from trawlkit.api import service
from trawlkit.api.classroom import router as classroom_router
from trawlkit.api.contract import fingerprint
from trawlkit.api.schemas import (
    BatchParseRequest,
    BatchParseResponse,
    BatchRunRequest,
    BatchRunResponse,
    BomOut,
    BomRequest,
    CalibrateRequest,
    CalibrateResponse,
    CatalogItem,
    ComponentCheckOut,
    ComponentCheckRequest,
    ComponentKindOut,
    ComponentOptimizeRequest,
    ComponentOptimizeResponse,
    ConstructionGuideOut,
    DesignRequest,
    DesignResponse,
    DoorSelectRequest,
    DoorSelectResponse,
    DoorTypePolarOut,
    EconomicsCompareOut,
    EconomicsCompareRequest,
    EconomicsOut,
    EconomicsRequest,
    ErratumOut,
    ExerciseInstanceOut,
    ExerciseSummaryOut,
    ExploreRequest,
    ExploreResponse,
    FoulingOut,
    GradeOut,
    GradeRequest,
    GuideFormat,
    HaulRequest,
    HaulResponse,
    Health,
    LabCheckRequest,
    LabOut,
    LabStepResultOut,
    LabSummaryOut,
    LayoutMode,
    LayoutResponse,
    NetCheckOut,
    OptimizeRequest,
    OptimizeResponse,
    ParamInfo,
    PlanView,
    PriceExportRequest,
    PriceParseRequest,
    PriceParseResponse,
    ProvenanceRow,
    ReportFormat,
    ScaledNetRequest,
    SeabedOut,
    SelectivityRequest,
    SelectivityResponse,
    SensorParseRequest,
    SensorParseResponse,
    SimulateRequest,
    SimulateResponse,
    SpeciesOut,
    TeachingLevel,
    UncertaintyRequest,
    UncertaintyResponse,
    Variant,
)
from trawlkit.i18n import normalize_lang, reset_lang, set_lang, t
from trawlkit.io.schema import Door, NetSpec, Vessel
from trawlkit.model import DesignResult


def _warm_catalog() -> None:
    """Carga las redes y el resumen del catálogo (memorizados) fuera del pedido."""
    service.net_presets()
    service.catalog_items()


@asynccontextmanager
async def _lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Prepara al arrancar lo caro de memorizar, para que ``/health`` responda al instante.

    En el plan gratuito de Render (0,15 CPU), calcular el catálogo dentro de ``/health``
    tardaba más que los 5 s del chequeo de salud, y los reintentos acumulados dejaban el
    servicio sin responder (despliegues fallidos de diciembre de 2026).
    """
    _contract()
    threading.Thread(target=_warm_catalog, name="trawlkit-warm", daemon=True).start()
    yield


app = FastAPI(
    title="trawlkit API",
    version=__version__,
    description="Diseño y dimensionamiento de redes de arrastre (motor trawlkit).",
    lifespan=_lifespan,
)

_origins = [o.strip() for o in os.environ.get("TRAWLKIT_CORS_ORIGINS", "*").split(",") if o]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["*"],
)
app.include_router(classroom_router)


@app.middleware("http")
async def _language(request: Request, call_next: Any) -> Any:
    """Idioma de los textos del pedido: ``?lang=en`` o ``Accept-Language`` (Fase 18)."""
    lang = request.query_params.get("lang") or request.headers.get("accept-language")
    token = set_lang(lang)
    try:
        response = await call_next(request)
    finally:
        reset_lang(token)
    response.headers["Content-Language"] = normalize_lang(lang)
    return response


@app.exception_handler(service.BadRequestError)
async def _bad_request(_: Request, exc: service.BadRequestError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(service.NotFoundError)
async def _not_found(_: Request, exc: service.NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": exc.args[0]})


@app.get("/health", response_model=Health)
async def health() -> Health:
    """Comprobación de vida, con la versión, la huella de rutas y el commit desplegado."""
    # Responde al instante (en el bucle de eventos, sin esperar al catálogo): ``nets_failed``
    # se informa una vez cargadas las redes, que se cargan en segundo plano al arrancar.
    commit = os.environ.get("RENDER_GIT_COMMIT") or os.environ.get("TRAWLKIT_COMMIT") or None
    failed = (sorted(service.NET_LOAD_ERRORS) or None) if service.nets_loaded() else None
    return Health(
        status="ok", version=__version__, contract=_contract(), commit=commit, nets_failed=failed
    )


@lru_cache(maxsize=1)
def _contract() -> str:
    return fingerprint(app.openapi())


@app.get("/catalog/nets", response_model=list[CatalogItem])
def list_nets(status: Literal["all", "published", "draft"] = "all") -> list[dict[str, Any]]:
    """Redes predefinidas: la FAO A-3 y el catálogo FAO.

    Cada una con familia, aparejo, potencia, fuente, validador y cobertura de procedencia;
    ``status`` filtra publicadas o borradores.
    """
    items = service.catalog_items()
    if status == "all":
        return items
    return [it for it in items if (it["status"] or "published") == status]


@app.get("/catalog/nets/{net_id}", response_model=NetSpec)
def get_net(net_id: str) -> NetSpec:
    """Especificación completa de una red predefinida (paneles, relingas, boyas)."""
    presets = service.net_presets()
    if net_id not in presets:
        raise HTTPException(404, t("red desconocida: {net!r}", net=net_id))
    return presets[net_id]


@app.get("/catalog/nets/{net_id}/provenance", response_model=list[ProvenanceRow])
def get_net_provenance(net_id: str) -> list[dict[str, Any]]:
    """Procedencia de cada valor de la red.

    Documento, página, figura y tipo (Excel, transcripto, derivado o supuesto) con su nota.
    """
    return service.net_provenance(net_id)


@app.get("/catalog/nets/{net_id}/check", response_model=NetCheckOut)
def get_net_check(net_id: str) -> dict[str, Any]:
    """Validador de consistencia de la red (empalmes, bocana, cortes, costados, datos)."""
    return service.net_check(net_id)


@app.get("/catalog/components", response_model=list[ComponentKindOut])
def list_component_kinds() -> list[dict[str, Any]]:
    """Tipos de componente (paño, cables, cabos, portones, boyas, cadenas) con su cantidad."""
    return service.component_kinds()


@app.get("/catalog/components/{kind}", response_model=list[dict[str, Any]])
def list_components(
    kind: str,
    brand: Annotated[list[str] | None, Query()] = None,
    region: str | None = None,
    generic: bool = False,
    status: Literal["published", "draft", "user", "all"] = "published",
) -> list[dict[str, Any]]:
    """Componentes de un tipo, con su procedencia.

    Filtros: marcas (``brand``, repetible; los genéricos siempre se incluyen), región del puerto,
    sólo genéricos y estado.
    """
    return service.component_list(
        kind, brand=brand, region=region, generic_only=generic, status=status
    )


@app.get("/catalog/components/{kind}/{item_id}", response_model=dict[str, Any])
def get_component(kind: str, item_id: str) -> dict[str, Any]:
    """Un componente con su procedencia, sus observaciones y su genérico equivalente."""
    return service.component_get(kind, item_id)


@app.post("/components/check", response_model=ComponentCheckOut)
def check_component(req: ComponentCheckRequest) -> dict[str, Any]:
    """Valida un componente cargado por el usuario (esquema y coherencia física)."""
    return service.component_check(req.model_dump())


@app.get("/catalog/vessels", response_model=list[Vessel])
def list_vessels(
    vessel_type: Annotated[str | None, Query(alias="type")] = None,
    region: str | None = None,
    status: str | None = None,
) -> list[Vessel]:
    """Buques del catálogo: los de la A-3 y la flota argentina (filtros: tipo, región, estado)."""
    return service.vessel_list(vessel_type, region, status)


@app.get("/catalog/doors", response_model=list[Door])
def list_doors() -> list[Door]:
    """Portones del catálogo con su polar CL/CD."""
    return list(service.door_presets().values())


@app.get("/catalog/door-polars", response_model=list[DoorTypePolarOut])
def list_door_polars() -> list[dict[str, Any]]:
    """Polar representativa de cada tipo de portón, con su fuente y el ángulo recomendado."""
    return service.door_type_polars()


@app.post("/doors/select", response_model=DoorSelectResponse)
def select_doors(req: DoorSelectRequest) -> dict[str, Any]:
    """Portones del catálogo que alcanzan la superficie equivalente del caso (Fase 19.3).

    Superficie requerida por portón del caso (Port!F215) llevada a cada portón con
    A₂ = A₁·CL₁/CL₂ más 10 % al pasar a un portón de más CL (Seafish 1993), con el control del
    peso (FAO Workbook), el ángulo de ataque recomendado y el largo de las patas de gallo.
    """
    with service.user_items(req.components):
        case = service.build_case(
            net=req.net,
            vessel=req.vessel,
            door=req.door,
            class_vessels=req.class_vessels,
            compat=req.compat,
            params=req.params,
        )
        return service.select_doors_case(
            case,
            brands=req.brands,
            region=req.region,
            generic_only=req.generic_only,
            types=req.types,
            margin=req.margin,
            max_results=req.max_results,
            include_light=req.include_light,
        )


@app.get("/catalog/fouling", response_model=list[FoulingOut])
def list_fouling() -> list[dict[str, Any]]:
    """Escenarios de ensuciamiento y colmatación de la red (nivel por zona)."""
    return service.fouling_catalogue()


@app.get("/catalog/species", response_model=list[SpeciesOut])
def list_species() -> list[dict[str, Any]]:
    """Especies para la selectividad, con la forma de su sección transversal (A VERIFICAR)."""
    return service.species_catalogue()


@app.get("/catalog/seabeds", response_model=list[SeabedOut])
def list_seabeds() -> list[dict[str, Any]]:
    """Tipos de fondo con el rozamiento del tren y de los portones (nominal y rango)."""
    return service.seabed_catalogue()


@app.get("/params", response_model=list[ParamInfo])
def list_params() -> list[dict[str, Any]]:
    """Parámetros de diseño sobrescribibles en ``DesignRequest.params``."""
    return service.params_info()


@app.get("/errata", response_model=list[ErratumOut])
def list_errata() -> list[ErratumOut]:
    """Erratas del libro Excel original."""
    return [ErratumOut(**e) for e in service.errata_catalogue()]


def _run(req: DesignRequest) -> DesignResult:
    with service.user_items(req.components):
        case = service.build_case(
            net=req.net,
            net_modified=req.net_modified,
            vessel=req.vessel,
            door=req.door,
            class_vessels=req.class_vessels,
            compat=req.compat,
            params=req.params,
        )
        return service.run_case(case)


_GUIDE_MEDIA = (
    "application/pdf",
    "text/html",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)


@app.post("/design", response_model=DesignResponse)
def design(req: DesignRequest) -> dict[str, Any]:
    """Calcula un caso de diseño completo."""
    result = _run(req)
    return {
        "case": service.to_jsonable(result.case.to_dict()),
        "summary": service.to_jsonable(result.summary()),
        "notes": list(result.notes),
        "result": service.to_jsonable(result.to_dict()),
    }


@app.post("/design/bom", response_model=BomOut)
def design_bom(req: BomRequest) -> dict[str, Any]:
    """Lista de materiales del caso: qué comprar, cuánto y su costo orientativo."""
    with service.user_items(req.components):
        case = service.build_case(
            net=req.net,
            net_modified=req.net_modified,
            vessel=req.vessel,
            door=req.door,
            class_vessels=req.class_vessels,
            compat=req.compat,
            params=req.params,
        )
        return service.design_bom(case, {k: v.model_dump() for k, v in req.prices.items()})


@app.post(
    "/design/plan", response_class=Response, responses={200: {"content": {"image/svg+xml": {}}}}
)
def design_plan(req: DesignRequest, view: PlanView = "sheet", variant: Variant = "std") -> Response:
    """Plano SVG del caso: lámina técnica (``sheet``) o escala real (``scale``)."""
    from trawlkit.drawing import net_scale_svg, net_sheet_svg

    if variant == "mod" and req.net_modified is None:
        raise HTTPException(422, t("variant 'mod' requiere net_modified"))
    result = _run(req)
    svg = (net_sheet_svg if view == "sheet" else net_scale_svg)(result, variant)
    return Response(svg, media_type="image/svg+xml")


def _build(req: DesignRequest) -> Any:
    return service.build_case(
        net=req.net,
        net_modified=req.net_modified,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        compat=req.compat,
        params=req.params,
    )


@app.post("/design/construction", response_model=ConstructionGuideOut)
def design_construction(
    req: DesignRequest,
    variant: Variant = "std",
    eye_allowance_m: float = Query(0.5, ge=0.0, le=5.0),
) -> dict[str, Any]:
    """Guía de construcción para el taller: hoja de corte, armado, montaje en relingas y cortes."""
    with service.user_items(req.components):
        return service.construction_guide(_build(req), variant, eye_allowance_m)


@app.post(
    "/design/construction/export",
    response_class=Response,
    responses={200: {"content": {m: {} for m in _GUIDE_MEDIA}}},
)
def design_construction_export(
    req: DesignRequest,
    format: GuideFormat = "pdf",  # noqa: A002
    variant: Variant = "std",
    eye_allowance_m: float = Query(0.5, ge=0.0, le=5.0),
) -> Response:
    """Guía de construcción en PDF o HTML (para imprimir en A4) o XLSX."""
    with service.user_items(req.components):
        try:
            data, media, name = service.construction_export(
                _build(req), variant, eye_allowance_m, format
            )
        except RuntimeError as exc:  # extra 'report' o 'excel' no instalado
            raise HTTPException(501, str(exc)) from exc
    return Response(
        data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{name}"'}
    )


@app.post("/economics", response_model=EconomicsOut)
def economics(req: EconomicsRequest) -> dict[str, Any]:
    """Economía de la operación: costo, ingreso y margen de una marea a cada velocidad.

    Devuelve la curva entre ``v_min_kn`` y ``v_max_kn``, la velocidad de mayor margen, la de
    menor costo por kg y la de menos gasoil por kg, y el año a la mejor. Sin precios, los
    montos salen en ``null`` y ``missing`` dice qué falta.
    """
    with service.user_items(req.components):
        return service.economics_case(_build(req), req.model_dump(mode="json"))


@app.post("/economics/compare", response_model=EconomicsCompareOut)
def economics_compare(req: EconomicsCompareRequest) -> dict[str, Any]:
    """Compara redes o buques con los mismos datos de operación; el primero es la base.

    Por caso: la marea a ``speed_kn`` (o a su velocidad de mayor margen), el año, el ahorro
    frente a la base y el repago del armado.
    """
    cases = []
    for c in req.cases:
        with service.user_items(c.case.components):
            cases.append((c.label, _build(c.case), c.gear_cost))
    return service.economics_compare(cases, req.model_dump(mode="json"))


@app.get("/teaching/exercises", response_model=list[ExerciseSummaryOut])
def teaching_exercises(
    chapter: str | None = None, level: TeachingLevel | None = None, topic: str | None = None
) -> list[dict[str, Any]]:
    """Banco de ejercicios, filtrado por capítulo del libro, nivel o tema."""
    return service.teaching_exercises(chapter, level, topic)


@app.get("/teaching/exercises/{exercise_id}", response_model=ExerciseInstanceOut)
def teaching_exercise(exercise_id: str, seed: int = Query(0, ge=0, le=2**31 - 1)) -> dict[str, Any]:
    """Un ejercicio con sus datos para la semilla (0 = los del libro), sin las respuestas."""
    return service.teaching_exercise(exercise_id, seed)


@app.post("/teaching/grade", response_model=GradeOut)
def teaching_grade(req: GradeRequest) -> dict[str, Any]:
    """Corrige las respuestas de un ejercicio de práctica y muestra la solución."""
    return service.teaching_grade(req.id, req.seed, dict(req.answers))


@app.get("/teaching/labs", response_model=list[LabSummaryOut])
def teaching_labs(
    chapter: str | None = None, level: TeachingLevel | None = None
) -> list[dict[str, Any]]:
    """Laboratorios guiados sobre la app."""
    return service.teaching_labs(chapter, level)


@app.get("/teaching/labs/{lab_id}", response_model=LabOut)
def teaching_lab(lab_id: str) -> dict[str, Any]:
    """Un laboratorio: caso de partida y pasos (sin las respuestas)."""
    return service.teaching_lab(lab_id)


@app.post("/teaching/labs/check", response_model=LabStepResultOut)
def teaching_lab_check(req: LabCheckRequest) -> dict[str, Any]:
    """Comprueba un paso de laboratorio sobre el caso del alumno y corrige sus preguntas."""
    return service.teaching_lab_check(
        req.lab_id, req.step_id, req.design.model_dump(mode="json"), dict(req.answers)
    )


@app.post("/design/layout", response_model=LayoutResponse)
def design_layout(
    req: DesignRequest, variant: Variant = "std", mode: LayoutMode = "schematic"
) -> dict[str, Any]:
    """Disposición 2D de la red (polígonos por plano, en metros) para el editor interactivo.

    Es la misma geometría que dibujan la lámina (``schematic``, malla estirada) y la escala real
    (``true_scale``, relingada); no corre el caso completo.
    """
    if variant == "mod" and req.net_modified is None:
        raise HTTPException(422, t("variant 'mod' requiere net_modified"))
    net = req.net_modified if variant == "mod" else req.net
    assert net is not None
    return service.layout_of(net, mode)


@app.post("/optimize", response_model=OptimizeResponse)
def optimize(req: OptimizeRequest) -> dict[str, Any]:
    """Optimiza la escala de la red y la velocidad de arrastre (malla + evolución diferencial)."""
    return service.optimize_case(
        net=req.net,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        objective=req.objective,
        margin=req.margin,
        s_bounds=req.s_bounds,
        v_bounds=req.v_bounds,
        grid=(req.grid.n_s, req.grid.n_v),
        refine=req.refine,
        seed=req.seed,
        propeller=req.propeller,
        door_angle=req.door_angle,
    )


@app.post("/optimize/components", response_model=ComponentOptimizeResponse)
def optimize_components(req: ComponentOptimizeRequest) -> dict[str, Any]:
    """Armado recomendado con componentes del catálogo (portón, cable, boyas e hilo).

    Devuelve el mejor armado, 2 o 3 alternativas (una genérica si el mejor no lo es) y la lista
    de materiales con el costo orientativo de cada uno.
    """
    with service.user_items(req.components):
        case = service.build_case(
            net=req.net,
            vessel=req.vessel,
            door=req.door,
            class_vessels=req.class_vessels,
            params=req.params,
        )
        return service.optimize_components_case(
            case,
            objective=req.objective,
            speed_kn=req.speed_kn,
            v_bounds=req.v_bounds,
            margin=req.margin,
            doors=req.doors,
            floats=req.floats,
            twines=req.twines,
            prices={k: v.model_dump() for k, v in req.prices.items()},
            currency=req.currency,
            max_doors=req.max_doors,
            max_floats=req.max_floats,
            max_twines=req.max_twines,
        )


BatchFormat = Literal["csv", "xlsx", "pdf", "html"]
TemplateKind = Literal["fleet", "nets", "cases"]


@app.post("/batch/parse", response_model=BatchParseResponse)
def batch_parse(req: BatchParseRequest) -> dict[str, Any]:
    """Lee una planilla de flota, redes o casos (CSV o XLSX): vista previa y observaciones."""
    return service.batch_parse(req.file.model_dump(), req.mode)


@app.post("/batch/run", response_model=BatchRunResponse)
def batch_run(req: BatchRunRequest) -> dict[str, Any]:
    """Calcula el lote: proyecta la red a cada buque de la flota, o calcula casos o redes."""
    return service.batch_run(req.model_dump(mode="json"))


@app.post(
    "/batch/export",
    response_class=Response,
    responses={
        200: {
            "content": {
                "text/csv": {},
                "application/pdf": {},
                "text/html": {},
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {},
            }
        }
    },
)
def batch_export(req: BatchRunRequest, format: BatchFormat = "xlsx") -> Response:
    """Lote exportado: CSV (resumen), XLSX (resumen, materiales, redes) o informe PDF/HTML."""
    data, media, name = service.batch_export(req.model_dump(mode="json"), format)
    return Response(
        data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{name}"'}
    )


@app.get(
    "/batch/template",
    response_class=Response,
    responses={200: {"content": {"text/csv": {}, "application/octet-stream": {}}}},
)
def batch_template(
    kind: TemplateKind = "fleet", format: Literal["xlsx", "csv"] = "xlsx"
) -> Response:
    """Plantilla de planilla (flota, redes o casos) con ejemplos y hoja de ayuda."""
    data, media, name = service.batch_template(kind, format)
    return Response(
        data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{name}"'}
    )


PriceFormat = Literal["csv", "xlsx"]


@app.post("/prices/parse", response_model=PriceParseResponse)
def prices_parse(req: PriceParseRequest) -> dict[str, Any]:
    """Lee una lista de precios (CSV o XLSX): clave, precio, moneda, unidad, fecha y fuente."""
    return service.prices_parse(req.file.model_dump(), req.currency)


@app.post(
    "/prices/export",
    response_class=Response,
    responses={
        200: {
            "content": {
                "text/csv": {},
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {},
            }
        }
    },
)
def prices_export(req: PriceExportRequest, format: PriceFormat = "csv") -> Response:  # noqa: A002
    """Lista de precios en CSV o XLSX (con las líneas sin precio como plantilla)."""
    data, media, name = service.prices_export(
        {k: v.model_dump() for k, v in req.prices.items()},
        [ln.model_dump() for ln in req.lines],
        format,
    )
    return Response(
        data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{name}"'}
    )


@app.post("/optimize/scaled-net", response_model=NetSpec)
def optimize_scaled_net(req: ScaledNetRequest) -> NetSpec:
    """Red escalada por ``s`` (mismas mallas y materiales), para usar el diseño optimizado."""
    return service.scaled_net(req.net, req.s)


@app.post("/simulate", response_model=SimulateResponse)
def simulate(req: SimulateRequest) -> dict[str, Any]:
    """Simula la forma de equilibrio de la red a varias velocidades (experimental)."""
    return service.simulate_case(
        net=req.net,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        compat=req.compat,
        speeds_kn=req.speeds_kn,
        resolution=req.resolution,
        cn=req.cn,
        ct=req.ct,
        knot_factor=req.knot_factor,
        door_spread_m=req.door_spread_m,
        include_geometry=req.include_geometry,
        mu=req.mu,
        scenario=None if req.scenario is None else req.scenario.model_dump(),
        params=req.params or None,
    )


@app.post("/simulate/explore", response_model=ExploreResponse)
def simulate_explore(req: ExploreRequest) -> dict[str, Any]:
    """Explorador: estados de la red, los portones y los cables al recorrer una variable."""
    return service.explore_case(
        net=req.net,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        compat=req.compat,
        variable=req.variable,
        values=req.values,
        speed_kn=req.speed_kn,
        resolution=req.resolution,
        cn=req.cn,
        ct=req.ct,
        scenario=req.scenario.model_dump(),
        include_geometry=req.include_geometry,
        species=req.species,
    )


@app.post("/simulate/selectivity", response_model=SelectivityResponse)
def simulate_selectivity(req: SelectivityRequest) -> dict[str, Any]:
    """Selectividad del copo por tamaño: curvas de retención por especie y variante de copo."""
    return service.selectivity_case(
        net=req.net,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        compat=req.compat,
        speed_kn=req.speed_kn,
        resolution=req.resolution,
        cn=req.cn,
        ct=req.ct,
        scenario=req.scenario.model_dump(),
        species=req.species,
        variants=[v.model_dump() for v in req.variants],
        contact=req.contact,
        zone_length_m=req.zone_length_m,
        lengths=req.lengths,
        include_geometry=req.include_geometry,
    )


@app.post("/simulate/uncertainty", response_model=UncertaintyResponse)
def simulate_uncertainty(req: UncertaintyRequest) -> dict[str, Any]:
    """Incertidumbre: bandas P10–P90 y sensibilidad por Monte Carlo (hipercubo latino)."""
    return service.uncertainty_case(
        net=req.net,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        compat=req.compat,
        speed_kn=req.speed_kn,
        resolution=req.resolution,
        cn=req.cn,
        ct=req.ct,
        scenario=req.scenario.model_dump(),
        samples=req.samples,
        seed=req.seed,
        inputs=None if req.inputs is None else [i.model_dump() for i in req.inputs],
        species=req.species,
    )


@app.post("/simulate/calibrate", response_model=CalibrateResponse)
def simulate_calibrate(req: CalibrateRequest) -> dict[str, Any]:
    """Calibración: ajusta parámetros del simulador a observaciones (DynamiT o sensores)."""
    return service.calibrate_case(
        net=req.net,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        compat=req.compat,
        resolution=req.resolution,
        scenario=req.scenario.model_dump(),
        reference=req.reference,
        observations=[o.model_dump() for o in req.observations],
        params=list(req.params),
        max_evals=req.max_evals,
    )


@app.post("/sensors/parse", response_model=SensorParseResponse)
def sensors_parse(req: SensorParseRequest) -> dict[str, Any]:
    """Lee un registro de sensores (CSV) y lo resume en tramos estacionarios y observaciones."""
    return service.parse_sensors(req.csv, req.by, req.width, req.min_rows)


@app.get(
    "/sensors/example",
    response_class=Response,
    responses={200: {"content": {"text/csv": {}}}},
)
def sensors_example() -> Response:
    """Registro de sensores de ejemplo (sintético, red FAO A-3) para probar la calibración."""
    return Response(
        service.sensor_example(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="registro_sensores_ejemplo.csv"'},
    )


@app.post("/simulate/haul", response_model=HaulResponse)
def simulate_haul(req: HaulRequest) -> dict[str, Any]:
    """Lance progresivo: la forma, la separación de portones y el tiro mientras entra captura."""
    return service.haul_case(
        net=req.net,
        vessel=req.vessel,
        door=req.door,
        class_vessels=req.class_vessels,
        compat=req.compat,
        speed_kn=req.speed_kn,
        catches_kg=req.catches_kg,
        resolution=req.resolution,
        cn=req.cn,
        ct=req.ct,
        scenario=req.scenario.model_dump(),
        include_geometry=req.include_geometry,
    )


_MEDIA = {
    "html": "text/html; charset=utf-8",
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


@app.post(
    "/design/report",
    response_class=Response,
    responses={200: {"content": {m: {} for m in _MEDIA.values()}}},
)
def design_report(req: DesignRequest, format: ReportFormat = "html") -> Response:  # noqa: A002
    """Informe del caso en HTML, PDF o XLSX."""
    from trawlkit.report.build import build_report

    result = _run(req)
    with tempfile.TemporaryDirectory() as tmp:
        try:
            paths = build_report(result, tmp, (format,))
        except RuntimeError as exc:  # extra 'report' no instalado
            raise HTTPException(501, str(exc)) from exc
        path = next(p for p in paths if p.suffix == f".{format}")
        content = Path(path).read_bytes()
    headers = {"Content-Disposition": f'attachment; filename="informe.{format}"'}
    if format == "html":
        headers = {}
    return Response(content, media_type=_MEDIA[format], headers=headers)
