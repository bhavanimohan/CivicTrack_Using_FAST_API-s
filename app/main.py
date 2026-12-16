"""Application entry point: wires everything together."""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from . import models  # noqa: F401  (registers tables on Base)
from .database import Base, SessionLocal, engine
from .routers import admin, auth, hod, issues, staff
from .seed import seed_admin
from .templating import BASE_DIR, render


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_admin(db)
    yield


app = FastAPI(title="CivicTrack", lifespan=lifespan)

# Login is remembered in a signed cookie. Set CIVICTRACK_SECRET in real use.
app.add_middleware(SessionMiddleware,
                   secret_key=os.getenv("CIVICTRACK_SECRET", "change-me-in-production"))

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
for module in (auth, issues, admin, hod, staff):
    app.include_router(module.router)


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 303:                       # "please log in" redirect
        return RedirectResponse(exc.headers["Location"], status_code=303)
    user = None
    user_id = request.session.get("user_id")
    if user_id:
        with SessionLocal() as db:
            user = db.get(models.User, user_id)
    return render(request, "error.html", user,
                  {"code": exc.status_code, "detail": exc.detail}, status_code=exc.status_code)
