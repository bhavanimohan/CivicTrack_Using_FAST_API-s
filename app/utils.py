"""Small helpers shared by routers."""
from urllib.parse import quote

from fastapi.responses import RedirectResponse
from pydantic import ValidationError


def field_errors(exc: ValidationError) -> dict:
    """Turn a Pydantic error into {field_name: message} for the templates."""
    result = {}
    for e in exc.errors():
        key = str(e["loc"][0]) if e["loc"] else "form"
        result[key] = e["msg"].replace("Value error, ", "")
    return result


def redirect(url: str, msg: str = None, error: str = None):
    """Redirect (303) and optionally show a message on the next page."""
    if msg:
        url += ("&" if "?" in url else "?") + "msg=" + quote(msg)
    if error:
        url += ("&" if "?" in url else "?") + "error=" + quote(error)
    return RedirectResponse(url, status_code=303)
