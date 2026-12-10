from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["pages"])

TEMPLATES_DIR = Path(__file__).parent.parent / "static" / "templates"


def _read_template(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return HTMLResponse(_read_template("index.html"))


@router.get("/losowanie", response_class=HTMLResponse)
async def draw_page(request: Request):
    return HTMLResponse(_read_template("draw.html"))


@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    return HTMLResponse(_read_template("admin.html"))
