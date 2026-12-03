from django.urls import path

from . import views

urlpatterns = [
    path("document", views.ocr_document),
    path("rib", views.ocr_rib),
    path("cni", views.ocr_cni),
    path("passeport", views.ocr_passeport),
]
