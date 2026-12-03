from pathlib import Path

from django.http import FileResponse, JsonResponse
from django.urls import include, path, re_path
from django.views.static import serve

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


def health(request):
    return JsonResponse({"status": "ok"})


def api_info(request):
    return JsonResponse(
        {
            "message": "OCR API fonctionne",
            "endpoints": {
                "document": "POST /ocr/document (multipart: recto, verso)",
                "rib": "POST /ocr/rib (multipart: recto)",
                "docs": "/api",
                "ui": "/",
                "health": "/health",
            },
        }
    )


def docs(request):
    docs_file = FRONTEND_DIR / "docs.html"
    if not docs_file.exists():
        return api_info(request)
    return FileResponse(open(docs_file, "rb"), content_type="text/html")


def index(request):
    index_file = FRONTEND_DIR / "index.html"
    if not index_file.exists():
        return api_info(request)
    return FileResponse(open(index_file, "rb"), content_type="text/html")


urlpatterns = [
    path("health", health),
    path("api", api_info),
    path("docs", docs),
    path("ocr/", include("ocr_api.urls")),
    path("static/<path:path>", serve, {"document_root": FRONTEND_DIR}),
    re_path(r"^$", index),
]
