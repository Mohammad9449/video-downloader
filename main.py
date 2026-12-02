import os
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from downloader import download_media, DOWNLOAD_DIR

app = FastAPI(title="منزّل الفيديو")

# ملفات ثابتة (CSS)
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


class LinkRequest(BaseModel):
    url: str
    mode: str = "video"


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    # التعديل هنا ليتوافق مع نسخ FastAPI الجديدة
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/api/download")
def api_download(req: LinkRequest):
    if not req.url.strip():
        raise HTTPException(status_code=400, detail="الرابط فاضي")
    if req.mode not in ("video", "audio"):
        raise HTTPException(status_code=400, detail="نوع التحميل غير صحيح")

    try:
        filename = download_media(req.url.strip(), req.mode)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "filename": filename,
        "file_url": f"/files/{filename}",
    }


@app.get("/files/{name}")
def get_file(name: str):
    path = os.path.join(DOWNLOAD_DIR, name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="الملف غير موجود")
    return FileResponse(path, filename=name)


@app.get("/api/health")
def health():
    return {"status": "ok"}