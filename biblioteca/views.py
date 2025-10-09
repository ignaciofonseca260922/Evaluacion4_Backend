# biblioteca/views.py
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import (
    Comuna, Nacionalidad, Direccion, Biblioteca,
    Autor, Libro, Lector, Prestamo
)
from .serializers import (
    ComunaSerializer, NacionalidadSerializer, DireccionSerializer, BibliotecaSerializer,
    AutorSerializer, LibroSerializer, LectorSerializer, PrestamoSerializer
)

class BaseViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]

class ComunaViewSet(BaseViewSet):
    queryset = Comuna.objects.all().order_by("nombre")
    serializer_class = ComunaSerializer
    search_fields = ["nombre", "codigo"]
    ordering_fields = ["nombre", "codigo"]

class NacionalidadViewSet(BaseViewSet):
    queryset = Nacionalidad.objects.all().order_by("nacionalidad")
    serializer_class = NacionalidadSerializer
    search_fields = ["pais", "nacionalidad"]
    ordering_fields = ["pais", "nacionalidad"]

class DireccionViewSet(BaseViewSet):
    queryset = Direccion.objects.select_related("comuna").all()
    serializer_class = DireccionSerializer
    search_fields = ["calle", "numero", "comuna__nombre"]
    filterset_fields = ["comuna"]

class BibliotecaViewSet(BaseViewSet):
    queryset = Biblioteca.objects.select_related("direccion", "direccion__comuna").all()
    serializer_class = BibliotecaSerializer
    search_fields = ["nombre", "direccion__calle", "direccion__comuna__nombre"]
    filterset_fields = ["direccion__comuna"]

class AutorViewSet(BaseViewSet):
    queryset = Autor.objects.select_related("nacionalidad").all().order_by("nombre")
    serializer_class = AutorSerializer
    search_fields = ["nombre", "nacionalidad__nacionalidad", "nacionalidad__pais"]
    filterset_fields = ["nacionalidad"]
    ordering_fields = ["nombre"]

class LibroViewSet(BaseViewSet):
    queryset = Libro.objects.select_related("autor", "biblioteca").all().order_by("titulo")
    serializer_class = LibroSerializer
    search_fields = ["titulo", "autor__nombre", "biblioteca__nombre"]
    filterset_fields = ["biblioteca", "autor", "habilitado"]
    ordering_fields = ["titulo", "paginas", "copias"]

class LectorViewSet(BaseViewSet):
    queryset = Lector.objects.select_related("direccion", "biblioteca").all().order_by("nombre")
    serializer_class = LectorSerializer
    search_fields = ["nombre", "rut", "biblioteca__nombre", "direccion__comuna__nombre"]
    filterset_fields = ["biblioteca", "habilitado"]
    ordering_fields = ["nombre", "rut"]

class PrestamoViewSet(BaseViewSet):
    queryset = Prestamo.objects.select_related("libro", "lector").all().order_by("-fecha_prestamo")
    serializer_class = PrestamoSerializer
    search_fields = ["libro__titulo", "lector__nombre"]
    filterset_fields = ["libro", "lector", "fecha_entrega__isnull"]
    ordering_fields = ["fecha_prestamo", "plazo_devolucion"]
