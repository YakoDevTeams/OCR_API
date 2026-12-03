from __future__ import annotations

import logging
import time

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from pydantic import ValidationError

from app.services.pipeline import (
    process_cni,
    process_document,
    process_passeport,
    process_rib,
    validate_upload,
)

logger = logging.getLogger(__name__)


def _json_model(result):
    return JsonResponse(result.model_dump())


def _error_response(exc: Exception, route: str):
    if isinstance(exc, ValidationError):
        return JsonResponse(
            {
                "detail": exc.errors(
                    include_url=False,
                    include_context=False,
                    include_input=False,
                )
            },
            status=422,
        )
    if isinstance(exc, ValueError):
        message = str(exc)
        code = (
            422
            if "critiques" in message.lower() or "type de document" in message.lower()
            else 400
        )
        return JsonResponse({"detail": message}, status=code)
    logger.exception("%s échoué", route)
    return JsonResponse(
        {"detail": f"Erreur lors du traitement OCR: {exc}"},
        status=500,
    )


def _read_upload(upload, label: str) -> bytes:
    if upload is None:
        raise ValueError(f"Le fichier {label} est obligatoire.")
    validate_upload(upload.name, upload.content_type)
    data = upload.read()
    if not data:
        raise ValueError(f"Le fichier {label} est obligatoire.")
    return data


@csrf_exempt
def ocr_document(request):
    started = time.perf_counter()
    try:
        recto = request.FILES.get("recto")
        verso = request.FILES.get("verso")
        recto_bytes = _read_upload(recto, "recto")
        verso_bytes = _read_upload(verso, "verso")

        result = process_document(
            recto_bytes,
            verso_bytes,
            recto_content_type=recto.content_type,
            verso_content_type=verso.content_type,
        )
        logger.info(
            "POST /ocr/document terminé en %.0f ms (type=%s)",
            (time.perf_counter() - started) * 1000,
            result.document_type,
        )
        return _json_model(result)
    except Exception as exc:  # noqa: BLE001
        return _error_response(exc, "POST /ocr/document")


@csrf_exempt
def ocr_rib(request):
    started = time.perf_counter()
    try:
        recto = request.FILES.get("recto")
        recto_bytes = _read_upload(recto, "recto")

        result = process_rib(recto_bytes, recto_content_type=recto.content_type)
        logger.info(
            "POST /ocr/rib terminé en %.0f ms",
            (time.perf_counter() - started) * 1000,
        )
        return _json_model(result)
    except Exception as exc:  # noqa: BLE001
        return _error_response(exc, "POST /ocr/rib")


def _ocr_two_faces(request, process_fn, result_route: str):
    started = time.perf_counter()
    try:
        recto = request.FILES.get("recto")
        verso = request.FILES.get("verso")
        recto_bytes = _read_upload(recto, "recto")
        verso_bytes = _read_upload(verso, "verso")

        result = process_fn(recto_bytes, verso_bytes)
        logger.info(
            "%s terminé en %.0f ms",
            result_route,
            (time.perf_counter() - started) * 1000,
        )
        return _json_model(result)
    except Exception as exc:  # noqa: BLE001
        return _error_response(exc, result_route)


@csrf_exempt
def ocr_cni(request):
    return _ocr_two_faces(request, process_cni, "POST /ocr/cni")


@csrf_exempt
def ocr_passeport(request):
    return _ocr_two_faces(request, process_passeport, "POST /ocr/passeport")
