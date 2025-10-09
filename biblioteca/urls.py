# biblioteca/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ComunaViewSet, NacionalidadViewSet, DireccionViewSet, BibliotecaViewSet,
    AutorViewSet, LibroViewSet, LectorViewSet, PrestamoViewSet
)

router = DefaultRouter()
router.register(r"comunas", ComunaViewSet)
router.register(r"nacionalidades", NacionalidadViewSet)
router.register(r"direcciones", DireccionViewSet)
router.register(r"bibliotecas", BibliotecaViewSet)
router.register(r"autores", AutorViewSet)
router.register(r"libros", LibroViewSet)
router.register(r"lectores", LectorViewSet)
router.register(r"prestamos", PrestamoViewSet)

urlpatterns = [ path("", include(router.urls)) ]
