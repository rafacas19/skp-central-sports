"""Dashboard routes (server-rendered, Spanish UI).

Every page depends on `auth.require_dashboard`; only /dashboard/login and the
static files are reachable without a session. Later phases extend NAV and add
their routes here — nav items appear as their pages land, so each phase ships
without dead links.
"""

from __future__ import annotations

import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
    status,
)
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from ..config import settings
from ..evaluations import MergeConflict
from ..models import (
    CONTACT_NONE,
    CONTACT_STATUSES,
    FEET,
    ROLE_LABELS,
    DashboardUser,
    Prospect,
    ProspectPhoto,
    Squad,
    SquadMember,
    decision_level,
    rating_level,
)
from ..measures import format_height, height_input
from ..positions import ROLES
from ..report import build_squad_workbook
from ..storage import Storage
from ..taxonomy import normalize_name
from . import auth, charts, forms, photos, queries, summaries, users

router = APIRouter(prefix="/dashboard", include_in_schema=False)

_BASE = Path(__file__).parent
static_files = StaticFiles(directory=_BASE / "static")
templates = Jinja2Templates(directory=_BASE / "templates")

# The scout works in Colombia; timestamps are stored UTC.
_TZ = queries.TZ

NAV = [
    ("Resumen", "/dashboard"),
    ("Partidos", "/dashboard/partidos"),
    ("Jugadores", "/dashboard/jugadores"),
    ("Selecciones", "/dashboard/selecciones"),
    ("Decisiones", "/dashboard/decisiones"),
]


def _fecha(value: datetime | date | None) -> str:
    """dd/mm/yyyy in the scout's timezone; empty for None.

    Plain dates (a contact day, not an instant) carry no timezone and are
    formatted as they are — shifting them would move the day."""
    if value is None:
        return ""
    if not isinstance(value, datetime):
        return value.strftime("%d/%m/%Y")
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(_TZ).strftime("%d/%m/%Y")


def _hora(value: datetime | None) -> str:
    """HH:MM in the scout's timezone; empty for None."""
    if value is None:
        return ""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(_TZ).strftime("%H:%M")


def _valoracion(value: float | None) -> str:
    """A 1–5 rating with a decimal comma and no spurious trailing ,0
    (4.0 → «4», 4.5 → «4,5»)."""
    if value is None:
        return "—"
    return f"{value:g}".replace(".", ",")


def _minuto(value: int | None) -> str:
    return f"{value}'" if value is not None else "—"


def _valor(value: int | None) -> str:
    """A USD estimate, abbreviated the way market values are quoted in Spanish
    («$1,2 M», «$250 mil»). Decimal comma, as in es-CO."""
    if not value:
        return "—"
    if value >= 1_000_000:
        millions = f"{value / 1_000_000:.1f}".rstrip("0").rstrip(".")
        return f"${millions.replace('.', ',')} M"
    if value >= 1_000:
        return f"${value // 1000} mil"
    return f"${value}"


def _contrato(year: int | None, month: int | None = None) -> str:
    """«06/2027», or just «2027» for a contract recorded by year only."""
    if year is None:
        return "—"
    return f"{month:02d}/{year}" if month else str(year)


# Cache-busting stamp for /dashboard/static URLs: a deploy restarts the
# process, so browsers fetch the new stylesheet instead of a cached one.
templates.env.globals["asset_v"] = str(int(time.time()))

templates.env.filters["fecha"] = _fecha
templates.env.filters["hora"] = _hora
templates.env.filters["valoracion"] = _valoracion
templates.env.filters["nivel"] = rating_level
templates.env.filters["nivel_decision"] = decision_level
templates.env.filters["minuto"] = _minuto
templates.env.filters["valor"] = _valor
templates.env.filters["estatura"] = format_height
templates.env.filters["contrato"] = _contrato
templates.env.globals["months"] = forms.MONTHS


ADMIN_NAV = ("Usuarios", "/dashboard/usuarios")


def _render(
    request: Request, template: str, context: dict, status_code: int = 200
) -> HTMLResponse:
    """Render a page with the shared chrome. The signed-in user (set by
    auth.require_dashboard) decides the nav and which controls show: write
    controls are hidden from read-only users, and the server refuses them
    anyway."""
    user = getattr(request.state, "dashboard_user", None)
    if isinstance(user, str):  # the "unset" sentinel: no session looked up
        user = None
    nav = list(NAV) + ([ADMIN_NAV] if user is not None and user.is_admin else [])
    return templates.TemplateResponse(
        request,
        template,
        {
            "nav": nav,
            "path": request.url.path,
            "csrf": auth.make_csrf_token(),
            "csrf_field": auth.CSRF_FIELD,
            "user": user,
            "role_label": ROLE_LABELS.get(user.role, "") if user is not None else "",
            "can_write": bool(user and user.can_write),
            "is_admin": bool(user and user.is_admin),
            **context,
        },
        status_code=status_code,
    )


# ── Login / logout (no session required) ─────────────────────────────────
_NOT_CONFIGURED = "El panel no está configurado (falta DASHBOARD_SECRET)."
_BAD_LOGIN = "Usuario o contraseña incorrectos."
_LOCKED = "Demasiados intentos. Espera unos minutos y vuelve a probar."


async def _login_hint() -> str | None:
    """What to tell a visitor when nobody can possibly sign in yet."""
    if await DashboardUser.exists():
        return None
    return ("Todavía no hay usuarios. Configura ADMIN_USERNAME y ADMIN_TEMP_PASSWORD "
            "en Render y vuelve a desplegar para crear el primer administrador.")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if not auth.configured():
        return _render(request, "login.html", {"error": _NOT_CONFIGURED, "username": ""})
    return _render(request, "login.html", {"error": await _login_hint(), "username": ""})


@router.post("/login")
async def login_submit(
    request: Request, username: str = Form(default=""), password: str = Form(default="")
):
    """Sign in with a username and password.

    One error message whatever went wrong (unknown user, wrong password,
    disabled account), and the same scrypt cost either way, so the page never
    reveals which usernames exist. Limited per IP and per username."""
    if not auth.configured():
        return _render(request, "login.html", {"error": _NOT_CONFIGURED, "username": ""})
    name = users.normalize_username(username)
    keys = (f"ip:{auth.client_ip(request)}", f"user:{name}")

    def fail(message: str = _BAD_LOGIN):
        return _render(request, "login.html", {"error": message, "username": username},
                       status_code=status.HTTP_401_UNAUTHORIZED)

    if any(auth.over_limit(k) for k in keys):
        return fail(_LOCKED)
    user = await DashboardUser.get_or_none(username=name) if name else None
    ok = user is not None and user.is_active and users.verify_password(password, user.password_hash)
    if user is None:
        users.burn_time(password)
    if not ok:
        for k in keys:
            auth.register_attempt(k)
        return fail()

    for k in keys:
        auth.clear_attempts(k)
    user.last_login_at = datetime.now(timezone.utc)
    await user.save(update_fields=["last_login_at"])
    target = auth.CHANGE_PASSWORD_PATH if user.must_change_password else "/dashboard"
    response = RedirectResponse(target, status_code=status.HTTP_303_SEE_OTHER)
    _set_session(response, user)
    return response


def _set_session(response: Response, user: DashboardUser) -> None:
    response.set_cookie(
        auth.COOKIE_NAME,
        auth.make_session_token(user),
        max_age=auth.SESSION_TTL_S,
        httponly=True,
        secure=auth.cookie_secure(),
        samesite="lax",
        path="/dashboard",
    )


@router.post("/logout")
async def logout(csrf: str = Form(default="")):
    auth.require_csrf(csrf)
    response = RedirectResponse("/dashboard/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(auth.COOKIE_NAME, path="/dashboard")
    return response


# ── Pages ────────────────────────────────────────────────────────────────
@router.get("", response_class=HTMLResponse, dependencies=[Depends(auth.require_dashboard)])
async def overview(request: Request):
    data = await queries.overview()
    return _render(request, "overview.html", data)


def _parse_date(raw: str | None) -> date | None:
    """A YYYY-MM-DD query param; anything malformed is treated as unset."""
    if not raw:
        return None
    try:
        return date.fromisoformat(raw)
    except ValueError:
        return None


@router.get(
    "/partidos", response_class=HTMLResponse, dependencies=[Depends(auth.require_dashboard)]
)
async def matches_page(
    request: Request,
    competicion: str | None = None,
    estado: str | None = None,
    desde: str | None = None,
    hasta: str | None = None,
    aviso: str | None = None,
):
    data = await queries.list_matches(
        competition=competicion or None,
        state=estado or None,
        date_from=_parse_date(desde),
        date_to=_parse_date(hasta),
    )
    filters = {
        "competicion": competicion or "",
        "estado": estado or "",
        "desde": desde or "",
        "hasta": hasta or "",
    }
    filters["any"] = any(filters.values())
    return _render(request, "matches.html", {**data, "filters": filters, "aviso": aviso})


@router.get(
    "/partidos/{session_id}",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def match_page(request: Request, session_id: int, aviso: str | None = None):
    data = await queries.match_detail(session_id)
    if data is None:
        return _render(
            request, "not_found.html",
            {"message": "Ese partido no existe.", "back": "/dashboard/partidos"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return _render(request, "match_detail.html", {**data, "aviso": aviso})


@router.get(
    "/jugadores", response_class=HTMLResponse, dependencies=[Depends(auth.require_dashboard)]
)
async def players_page(
    request: Request,
    q: str | None = None,
    equipo: str | None = None,
    decision: str | None = None,
    valoracion_min: str | None = None,
    posicion: str | None = None,
    edad: str | None = None,
    pie: str | None = None,
    nacionalidad: str | None = None,
    contacto: str | None = None,
    orden: str | None = None,
    eliminados: int | None = None,
):
    try:
        rating_min = float(valoracion_min) if valoracion_min else None
    except ValueError:
        rating_min = None
    data = await queries.list_players(
        q=q or None,
        team=equipo or None,
        decision=decision or None,
        rating_min=rating_min,
        position=posicion or None,
        age_bucket=edad or None,
        foot=pie or None,
        nationality=nacionalidad or None,
        contact=contacto or None,
        sort=orden or None,
    )
    filters = {
        "q": q or "",
        "equipo": equipo or "",
        "decision": decision or "",
        "valoracion_min": valoracion_min if rating_min is not None else "",
        "posicion": posicion or "",
        "edad": edad or "",
        "pie": pie or "",
        "nacionalidad": nacionalidad or "",
        "contacto": contacto or "",
        "orden": orden or "",
    }
    # `orden` alone is a sort, not a filter — it must not light up "quitar filtros".
    filters["any"] = any(v for k, v in filters.items() if k != "orden")
    return _render(
        request, "players.html", {**data, "filters": filters, "deleted": eliminados}
    )


# ── Creating a player from scratch ───────────────────────────────────────
# Declared before /jugadores/{prospect_id}: routes match in declaration order,
# and "nuevo" would otherwise be read as a (non-numeric) prospect id.
_NEW_PLAYER_FIELDS = (
    "nombre", "equipo", "posicion", "dorsal", "anio_nacimiento", "edad",
    "estatura", "peso", "pie", "nacionalidad", "procedencia", "valor",
    "contrato_mes", "contrato_hasta", "agente", "telefono_agente", "video", "transfermarkt",
    "valoracion", "decision",
    "notas", "estado_contacto", "fecha_contacto", "notas_contacto",
)


def _new_context(values: dict[str, str]) -> dict:
    """Everything the create form needs: the values typed so far (empty on a
    first visit) and the same option lists the edit form offers."""
    return {
        "values": {f: values.get(f, "") for f in _NEW_PLAYER_FIELDS},
        "positions": [r.role for r in ROLES],
        "feet": FEET,
        "ratings": list(forms.RATING_CHOICES),
        "decisions": forms.DECISION_LABELS,
        "contact_statuses": CONTACT_STATUSES,
    }


@router.get(
    "/jugadores/nuevo",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def player_new_page(request: Request):
    return _render(
        request, "player_new.html",
        {**_new_context({}), "errors": {}, "collision": None},
    )


@router.post("/jugadores/nuevo", dependencies=[Depends(auth.require_dashboard)])
async def player_new_submit(request: Request):
    submitted = {k: str(v) for k, v in (await request.form()).items()}
    auth.require_csrf(submitted.get(auth.CSRF_FIELD))

    updates, errors = forms.parse_player_form(submitted)
    # Unlike editing, a nameless profile makes no sense here: an unidentified
    # player is something the bot creates mid-match from a shirt number, not
    # something anyone would type into a form.
    if not updates.get("name"):
        errors["nombre"] = "El nombre es obligatorio."
    context = {**_new_context(submitted), "collision": None}
    if errors:
        return _render(
            request, "player_new.html", {**context, "errors": errors},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    forms.apply_identity(updates)
    chat_id = await queries.scout_chat_id()
    existing = await queries.identity_taken(
        chat_id, updates["normalized_name"], updates.get("normalized_team", "")
    )
    if existing is not None:
        return _render(
            request, "player_new.html",
            {
                **context,
                "errors": {},
                "collision": {"id": existing.id, "name": queries.display_name(existing)},
            },
            status_code=status.HTTP_409_CONFLICT,
        )

    created = await Prospect.create(agent_chat_id=chat_id, **updates)
    return RedirectResponse(
        f"/dashboard/jugadores/{created.id}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get(
    "/decisiones", response_class=HTMLResponse, dependencies=[Depends(auth.require_dashboard)]
)
async def decisions_page(
    request: Request,
    posicion: str | None = None,
    edad: str | None = None,
    equipo: str | None = None,
):
    data = await queries.decision_board(
        position=posicion or None, age_bucket=edad or None, team=equipo or None
    )
    filters = {
        "posicion": posicion or "",
        "edad": edad or "",
        "equipo": equipo or "",
    }
    filters["any"] = any(filters.values())
    return _render(request, "decisions.html", {**data, "filters": filters})


# ── Deleting players ─────────────────────────────────────────────────────
# Declared before /jugadores/{prospect_id} for the same reason as "nuevo".
def _ids(raw: list[str]) -> list[int]:
    return sorted({int(v) for v in raw if v.strip().isdigit()})


@router.get(
    "/jugadores/eliminar",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def players_delete_page(request: Request, ids: list[str] = Query(default=[])):
    """Confirm before deleting: one player from his profile, or the ones ticked
    in the list. Looking at this page deletes nothing."""
    players = await queries.delete_preview(_ids(ids))
    back = f"/dashboard/jugadores/{players[0]['id']}" if len(players) == 1 else "/dashboard/jugadores"
    return _render(request, "player_delete.html", {"players": players, "back": back})


@router.post("/jugadores/eliminar", dependencies=[Depends(auth.require_dashboard)])
async def players_delete(request: Request):
    form = await request.form()
    auth.require_csrf(str(form.get(auth.CSRF_FIELD) or ""))
    deleted = await Storage().delete_prospects(_ids([str(v) for v in form.getlist("ids")]))
    return RedirectResponse(
        f"/dashboard/jugadores?eliminados={deleted}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get(
    "/jugadores/{prospect_id}",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def player_page(request: Request, prospect_id: int, background_tasks: BackgroundTasks):
    data = await queries.player_detail(prospect_id)
    if data is None:
        return _render(
            request, "not_found.html",
            {"message": "Ese jugador no existe.", "back": "/dashboard/jugadores"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    summary = await summaries.get_or_refresh(prospect_id, background_tasks)
    chart = charts.rating_chart(data["rating_history"])
    chart_narrow = charts.rating_chart(data["rating_history"], width=charts.NARROW_WIDTH)
    # Imported here: profile_report itself imports this module.
    from .profile_report import section_averages

    return _render(request, "player_detail.html", {
        **data, "summary": summary, "chart": chart, "chart_narrow": chart_narrow,
        "section_averages": await section_averages(prospect_id),
    })


@router.get(
    "/foto/{prospect_id}", dependencies=[Depends(auth.require_dashboard)]
)
async def player_photo(prospect_id: int):
    """The player's photo: one uploaded on the panel, else his Telegram photo.

    Telegram needs the bot token to serve the file, so the browser can never
    fetch it directly. A missing or unreachable photo is a 404, which the card
    already handles by showing initials."""
    uploaded = await ProspectPhoto.get_or_none(prospect_id=prospect_id)
    if uploaded is not None:
        # Replaceable from the panel, so the browser must revalidate.
        return Response(
            bytes(uploaded.data), media_type=uploaded.mime,
            headers={"Cache-Control": "private, no-cache"},
        )
    p = await Prospect.get_or_none(id=prospect_id)
    if p is None or not p.photo_file_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    payload = await photos.fetch(p.photo_file_id)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    content, content_type = payload
    return Response(
        content,
        media_type=content_type,
        # The file_id is immutable, so the browser can hold on to it.
        headers={"Cache-Control": "private, max-age=86400"},
    )


# ── Uploading a photo ────────────────────────────────────────────────────
_PHOTO_MAX_BYTES = 5 * 1024 * 1024


def _image_type(data: bytes) -> str | None:
    """The image's real type from its first bytes — never the browser's word."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def _photo_redirect(prospect_id: int, aviso: str | None = None) -> RedirectResponse:
    url = f"/dashboard/jugadores/{prospect_id}/editar"
    return RedirectResponse(
        f"{url}?foto={aviso}" if aviso else url, status_code=status.HTTP_303_SEE_OTHER
    )


@router.post("/jugadores/{prospect_id}/foto", dependencies=[Depends(auth.require_dashboard)])
async def player_photo_upload(
    request: Request,
    prospect_id: int,
    foto: UploadFile | None = File(default=None),
    csrf: str = Form(default=""),
):
    """Store a photo sent from the panel (jpg, png or webp, up to 5 MB)."""
    auth.require_csrf(csrf)
    if not await Prospect.filter(id=prospect_id).exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    data = await foto.read(_PHOTO_MAX_BYTES + 1) if foto is not None else b""
    if not data:
        return _photo_redirect(prospect_id, "vacia")
    if len(data) > _PHOTO_MAX_BYTES:
        return _photo_redirect(prospect_id, "grande")
    mime = _image_type(data)
    if mime is None:
        return _photo_redirect(prospect_id, "formato")
    existing = await ProspectPhoto.get_or_none(prospect_id=prospect_id)
    if existing is None:
        await ProspectPhoto.create(prospect_id=prospect_id, data=data, mime=mime)
    else:
        existing.data, existing.mime = data, mime
        await existing.save()
    return _photo_redirect(prospect_id, "ok")


@router.post(
    "/jugadores/{prospect_id}/foto/quitar", dependencies=[Depends(auth.require_dashboard)]
)
async def player_photo_remove(prospect_id: int, csrf: str = Form(default="")):
    """Drop the uploaded photo; the Telegram one, if any, shows again."""
    auth.require_csrf(csrf)
    await ProspectPhoto.filter(prospect_id=prospect_id).delete()
    return _photo_redirect(prospect_id, "quitada")


# ── Editing a player ─────────────────────────────────────────────────────
def _form_values(p: Prospect) -> dict[str, str]:
    """Current prospect values keyed by form field name, as strings."""

    def s(value: object | None) -> str:
        return "" if value is None else str(value)

    return {
        "nombre": p.name or "",
        "equipo": p.team or "",
        "posicion": p.position or "",
        "dorsal": s(p.shirt_number),
        "anio_nacimiento": s(p.birth_year),
        "edad": s(p.age),
        "estatura": height_input(p.height_cm),
        "peso": s(p.weight_kg),
        "pie": p.preferred_foot or "",
        "nacionalidad": p.nationality or "",
        "procedencia": p.origin_club or "",
        "valor": s(p.market_value_usd),
        "contrato_mes": s(p.contract_month),
        "contrato_hasta": s(p.contract_year),
        "agente": p.agent_name or "",
        "telefono_agente": p.agent_phone or "",
        "video": p.video_url or "",
        "transfermarkt": p.transfermarkt_url or "",
        "valoracion": f"{p.latest_rating:g}" if p.latest_rating is not None else "",
        "decision": p.decision_status or "",
        "notas": p.notes or "",
        "estado_contacto": p.contact_status or "",
        # The date input speaks ISO; `_fecha` is for display only.
        "fecha_contacto": p.last_contact_at.isoformat() if p.last_contact_at else "",
        "notas_contacto": p.contact_notes or "",
    }


def _edit_context(p: Prospect, values: dict[str, str]) -> dict:
    """Everything the edit form needs: current values, option lists, and the
    player's own off-list position/rating kept as selectable options so opening
    and saving the form never silently rewrites what the bot captured."""
    positions = [r.role for r in ROLES]
    current_position = (values.get("posicion") or "").strip()
    if current_position and current_position not in positions:
        positions = [current_position, *positions]
    ratings = list(forms.RATING_CHOICES)
    current_rating = (values.get("valoracion") or "").strip()
    if current_rating and current_rating not in ratings:
        ratings = sorted([*ratings, current_rating], key=float)
    return {
        "player": {"id": p.id, "name": queries.display_name(p)},
        "values": values,
        "positions": positions,
        "feet": FEET,
        "ratings": ratings,
        "decisions": forms.DECISION_LABELS,
        "contact_statuses": CONTACT_STATUSES,
    }


@router.get(
    "/jugadores/{prospect_id}/editar",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def player_edit_page(request: Request, prospect_id: int, foto: str | None = None):
    p = await queries.get_prospect(prospect_id)
    if p is None:
        return _render(
            request, "not_found.html",
            {"message": "Ese jugador no existe.", "back": "/dashboard/jugadores"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    context = _edit_context(p, _form_values(p))
    photo = {
        "uploaded": await ProspectPhoto.filter(prospect_id=prospect_id).exists(),
        "telegram": bool(p.photo_file_id),
        "aviso": foto,
    }
    return _render(
        request, "player_edit.html",
        {**context, "errors": {}, "collision": None, "photo": photo},
    )


@router.post(
    "/jugadores/{prospect_id}/editar", dependencies=[Depends(auth.require_dashboard)]
)
async def player_edit_submit(request: Request, prospect_id: int):
    p = await queries.get_prospect(prospect_id)
    if p is None:
        return _render(
            request, "not_found.html",
            {"message": "Ese jugador no existe.", "back": "/dashboard/jugadores"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    submitted = {k: str(v) for k, v in (await request.form()).items()}
    auth.require_csrf(submitted.get(auth.CSRF_FIELD))

    updates, errors = forms.parse_player_form(submitted, current_position=p.position)
    context = _edit_context(p, {**_form_values(p), **submitted})
    if errors:
        return _render(
            request, "player_edit.html",
            {**context, "errors": errors, "collision": None},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    forms.apply_identity(updates)
    # Renaming into a player who already exists would split one person across two
    # records. Offer the merge instead of saving, keeping what was typed on screen.
    if "normalized_name" in updates:
        other = await queries.identity_collision(
            p,
            updates["normalized_name"],
            updates.get("normalized_team", p.normalized_team or ""),
        )
        if other is not None:
            return _render(
                request, "player_edit.html",
                {
                    **context,
                    "errors": {},
                    "collision": {"id": other.id, "name": queries.display_name(other)},
                },
                status_code=status.HTTP_409_CONFLICT,
            )

    await Storage().update_prospect(prospect_id, **updates)
    return RedirectResponse(
        f"/dashboard/jugadores/{prospect_id}", status_code=status.HTTP_303_SEE_OTHER
    )


# ── Contact follow-up ────────────────────────────────────────────────────
@router.post(
    "/jugadores/{prospect_id}/contacto", dependencies=[Depends(auth.require_dashboard)]
)
async def player_contact_submit(
    request: Request,
    prospect_id: int,
    estado: str = Form(...),
    csrf: str = Form(default=""),
):
    """One-click status change from the player profile.

    Moving a player forward in the funnel stamps today as the last contact — the
    click *is* the record that a conversation happened. Moving back to "Sin
    contactar" clears both, which is the only way to undo a misclick without
    opening the edit form."""
    auth.require_csrf(csrf)
    if estado not in CONTACT_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Estado de contacto no válido."
        )
    p = await Prospect.get_or_none(id=prospect_id)
    if p is None:
        return _render(
            request, "not_found.html",
            {"message": "Ese jugador no existe.", "back": "/dashboard/jugadores"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    if estado == CONTACT_NONE:
        await Prospect.filter(id=prospect_id).update(
            contact_status=None, last_contact_at=None
        )
    else:
        await Prospect.filter(id=prospect_id).update(
            contact_status=estado, last_contact_at=datetime.now(_TZ).date()
        )
    return RedirectResponse(
        f"/dashboard/jugadores/{prospect_id}", status_code=status.HTTP_303_SEE_OTHER
    )


# ── Merging two profiles of the same player ──────────────────────────────
@router.get(
    "/jugadores/{prospect_id}/fusionar",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def player_merge_page(request: Request, prospect_id: int, con: int | None = None):
    data = await queries.merge_candidates(prospect_id)
    if data is None:
        return _render(
            request, "not_found.html",
            {"message": "Ese jugador no existe.", "back": "/dashboard/jugadores"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    selected = next((c for c in data["candidates"] if c["id"] == con), None)
    return _render(request, "player_merge.html", {**data, "selected": selected})


@router.post(
    "/jugadores/{prospect_id}/fusionar", dependencies=[Depends(auth.require_dashboard)]
)
async def player_merge_submit(
    request: Request,
    prospect_id: int,
    con: int = Form(...),
    csrf: str = Form(default=""),
):
    auth.require_csrf(csrf)
    keep = await Prospect.get_or_none(id=prospect_id)
    drop = await Prospect.get_or_none(id=con)
    if keep is None or drop is None or keep.id == drop.id:
        return _render(
            request, "not_found.html",
            {"message": "No se pudo fusionar: alguno de los perfiles no existe.",
             "back": "/dashboard/jugadores"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    try:
        await Storage().merge_prospects(keep.id, drop.id)
    except MergeConflict as exc:
        data = await queries.merge_candidates(keep.id)
        selected = next((c for c in data["candidates"] if c["id"] == drop.id), None)
        return _render(
            request, "player_merge.html",
            {**data, "selected": selected, "error": str(exc)},
            status_code=status.HTTP_409_CONFLICT,
        )
    return RedirectResponse(
        f"/dashboard/jugadores/{keep.id}", status_code=status.HTTP_303_SEE_OTHER
    )


# ── Selecciones (national squads) ────────────────────────────────────────
# A squad is a call-up list, not a team: the players in it keep their club in
# `team`, so nobody is duplicated into a "club" copy and a "national" copy.
_XLSX_MEDIA = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


async def _squads_context(nombre: str = "", categoria: str = "", error: str | None = None) -> dict:
    return {
        "squads": await queries.list_squads(),
        "values": {"nombre": nombre, "categoria": categoria},
        "error": error,
    }


def _squad_missing(request: Request):
    return _render(
        request, "not_found.html",
        {"message": "Esa selección no existe.", "back": "/dashboard/selecciones"},
        status_code=status.HTTP_404_NOT_FOUND,
    )


@router.get(
    "/selecciones",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def squads_page(request: Request):
    return _render(request, "squads.html", await _squads_context())


@router.post("/selecciones", dependencies=[Depends(auth.require_dashboard)])
async def squad_create(
    request: Request,
    nombre: str = Form(default=""),
    categoria: str = Form(default=""),
    csrf: str = Form(default=""),
):
    """Create a squad from a typed name.

    The age group is derived from the name the same way club names are split
    ("Selección Colombia U15" → Colombia / Sub-15). The category field overrides
    it, so a group the parser doesn't know can still be spelled out."""
    auth.require_csrf(csrf)
    name, derived = queries.squad_name_and_category(nombre)
    category = categoria.strip() or derived or None
    error = None
    if not name:
        error = "El nombre de la selección es obligatorio."
    elif len(name) > 120:
        error = "El nombre no puede pasar de 120 caracteres."
    elif category and len(category) > 60:
        error = "La categoría no puede pasar de 60 caracteres."
    chat_id = await queries.scout_chat_id()
    if error is None and await queries.squad_taken(chat_id, normalize_name(name), category):
        error = "Ya existe una selección con ese nombre y esa categoría."
    if error:
        return _render(
            request, "squads.html",
            await _squads_context(nombre, categoria, error),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    squad = await Squad.create(
        agent_chat_id=chat_id,
        name=name,
        normalized_name=normalize_name(name),
        category=category,
    )
    return RedirectResponse(
        f"/dashboard/selecciones/{squad.id}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get(
    "/selecciones/{squad_id}",
    response_class=HTMLResponse,
    dependencies=[Depends(auth.require_dashboard)],
)
async def squad_page(request: Request, squad_id: int, aviso: str | None = None):
    data = await queries.squad_detail(squad_id)
    if data is None:
        return _squad_missing(request)
    return _render(request, "squad_detail.html", {**data, "aviso": aviso})


@router.get("/selecciones/{squad_id}/excel", dependencies=[Depends(auth.require_dashboard)])
async def squad_excel(squad_id: int):
    """The squad list as the .xlsx the client already works in."""
    squad = await Squad.get_or_none(id=squad_id)
    if squad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    title = queries.squad_title(squad)
    payload = build_squad_workbook(title, await queries.squad_players(squad_id))
    # The name carries accents, so only the RFC 5987 form is sent.
    disposition = f"attachment; filename*=UTF-8''{quote(title + '.xlsx')}"
    return Response(payload, media_type=_XLSX_MEDIA, headers={"Content-Disposition": disposition})


@router.post(
    "/selecciones/{squad_id}/jugadores", dependencies=[Depends(auth.require_dashboard)]
)
async def squad_add_player(
    request: Request,
    squad_id: int,
    jugador: int = Form(...),
    csrf: str = Form(default=""),
):
    auth.require_csrf(csrf)
    squad = await Squad.get_or_none(id=squad_id)
    player = await Prospect.get_or_none(id=jugador)
    if squad is None or player is None:
        return _squad_missing(request)
    # Already called up: say so instead of failing on the unique pair.
    if await SquadMember.filter(squad_id=squad_id, prospect_id=jugador).exists():
        return RedirectResponse(
            f"/dashboard/selecciones/{squad_id}?aviso=repetido",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    await SquadMember.create(squad_id=squad_id, prospect_id=jugador)
    return RedirectResponse(
        f"/dashboard/selecciones/{squad_id}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.post(
    "/selecciones/{squad_id}/jugadores/{prospect_id}/quitar",
    dependencies=[Depends(auth.require_dashboard)],
)
async def squad_remove_player(
    request: Request, squad_id: int, prospect_id: int, csrf: str = Form(default="")
):
    """Take a player off the list. The player himself is untouched."""
    auth.require_csrf(csrf)
    await SquadMember.filter(squad_id=squad_id, prospect_id=prospect_id).delete()
    return RedirectResponse(
        f"/dashboard/selecciones/{squad_id}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.post(
    "/selecciones/{squad_id}/eliminar", dependencies=[Depends(auth.require_dashboard)]
)
async def squad_delete(request: Request, squad_id: int, csrf: str = Form(default="")):
    """Delete the list. Its players keep every observation and stay in Jugadores."""
    auth.require_csrf(csrf)
    await Squad.filter(id=squad_id).delete()  # memberships go with it (CASCADE)
    return RedirectResponse(
        "/dashboard/selecciones", status_code=status.HTTP_303_SEE_OTHER
    )


@router.post(
    "/jugadores/{prospect_id}/seleccion", dependencies=[Depends(auth.require_dashboard)]
)
async def player_squad_add(
    request: Request,
    prospect_id: int,
    seleccion: int = Form(...),
    csrf: str = Form(default=""),
):
    """Call a player up from his own profile."""
    auth.require_csrf(csrf)
    player = await Prospect.get_or_none(id=prospect_id)
    squad = await Squad.get_or_none(id=seleccion)
    if player is None or squad is None:
        return _render(
            request, "not_found.html",
            {"message": "No se pudo añadir: el jugador o la selección no existe.",
             "back": "/dashboard/jugadores"},
            status_code=status.HTTP_404_NOT_FOUND,
        )
    if not await SquadMember.filter(squad_id=seleccion, prospect_id=prospect_id).exists():
        await SquadMember.create(squad_id=seleccion, prospect_id=prospect_id)
    return RedirectResponse(
        f"/dashboard/jugadores/{prospect_id}", status_code=status.HTTP_303_SEE_OTHER
    )
