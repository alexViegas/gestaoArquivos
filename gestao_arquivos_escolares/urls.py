from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("localizador.urls")),
    path("", include("estudantes.urls")),
    path("", include("profissionais.urls")),
    path("", include("documentos.urls")),
]
