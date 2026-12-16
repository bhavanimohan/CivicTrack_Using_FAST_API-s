"""Login, register (citizens) and logout."""
from fastapi import APIRouter, Depends, Form, Request
from pydantic import ValidationError
from sqlalchemy.orm import Session

from .. import crud_user, schemas
from ..database import get_db
from ..enums import Role
from ..security import verify_password
from ..templating import render
from ..utils import field_errors, redirect

router = APIRouter(include_in_schema=False)


@router.get("/login")
def login_page(request: Request):
    return render(request, "login.html", None, {"form": {}, "login_error": None})


@router.post("/login")
def login(request: Request, email: str = Form(""), password: str = Form(""),
          db: Session = Depends(get_db)):
    user = crud_user.get_by_email(db, email)
    if not user or not verify_password(password, user.password_hash):
        return render(request, "login.html", None,
                      {"form": {"email": email}, "login_error": "Wrong email or password."},
                      status_code=401)
    request.session["user_id"] = user.id
    return redirect("/")


@router.get("/register")
def register_page(request: Request):
    return render(request, "register.html", None, {"form": {}, "errors": {}})


@router.post("/register")
def register(request: Request, name: str = Form(""), email: str = Form(""),
             password: str = Form(""), db: Session = Depends(get_db)):
    form = {"name": name, "email": email}
    try:
        data = schemas.RegisterData(name=name, email=email, password=password)
    except ValidationError as exc:
        return render(request, "register.html", None,
                      {"form": form, "errors": field_errors(exc)}, status_code=422)
    if crud_user.get_by_email(db, data.email):
        return render(request, "register.html", None,
                      {"form": form, "errors": {"email": "This email is already registered."}},
                      status_code=422)
    user = crud_user.create_user(db, data.name, data.email, data.password, Role.CITIZEN)
    request.session["user_id"] = user.id
    return redirect("/", msg="Welcome to CivicTrack!")


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return redirect("/login")
