import os

from django.apps import AppConfig


class OcrApiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ocr_api"

    def ready(self):
        # OpenCV / torch : 1 thread chacun (les threads comptent dans la
        # limite de processus LVE cPanel)
        try:
            import cv2

            cv2.setNumThreads(1)
        except Exception:
            pass
        try:
            import torch

            torch.set_num_threads(1)
        except Exception:
            pass

        # Warmup OCR optionnel (OCR_WARMUP=1 pour activer ; laisser 0 sur cPanel)
        if os.getenv("OCR_WARMUP", "0").strip().lower() in {"1", "true", "yes", "on"}:
            try:
                from app.services.ocr import ocr_service

                ocr_service.warmup()
            except Exception:
                pass
