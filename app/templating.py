"""Shared Jinja2 environment plus a small render helper."""
from pathlib import Path

from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def render(request, name, user=None, context=None, status_code=200):
    """Render a template. Always passes the logged-in user and flash messages."""
    ctx = {
        "user": user,
        "msg": request.query_params.get("msg"),
        "error": request.query_params.get("error"),
    }
    ctx.update(context or {})
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)
