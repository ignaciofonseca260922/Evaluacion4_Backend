from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import *
from .serializers import *

class BaseViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]

class ComunaViewSet(BaseViewSet):
    queryset = Comuna.objects.all().order_by("nombre")
    serializer_class = ComunaSerializer
    search_fields = ["nombre", "codigo"]

class NacionalidadViewSet(BaseViewSet):
    queryset = Nacionalidad.objects.all().order_by("nacionalidad")
    serializer_class = NacionalidadSerializer
    search_fields = ["pais", "nacionalidad"]

class DireccionViewSet(BaseViewSet):
    queryset = Direccion.objects.select_related("comuna").all()
    serializer_class = DireccionSerializer
    filterset_fields = ["comuna"]

class BibliotecaViewSet(BaseViewSet):
    queryset = Biblioteca.objects.select_related("direccion").all()
    serializer_class = BibliotecaSerializer
    search_fields = ["nombre"]

class AutorViewSet(BaseViewSet):
    queryset = Autor.objects.select_related("nacionalidad").all().order_by("nombre")
    serializer_class = AutorSerializer
    filterset_fields = ["nacionalidad"]

class LibroViewSet(BaseViewSet):
    queryset = Libro.objects.select_related("autor", "biblioteca").all().order_by("titulo")
    serializer_class = LibroSerializer
    search_fields = ["titulo"]
    filterset_fields = ["autor", "habilitado"]

class LectorViewSet(BaseViewSet):
    queryset = Lector.objects.select_related("direccion", "biblioteca").all()
    serializer_class = LectorSerializer
    search_fields = ["nombre", "rut"]

class PrestamoViewSet(BaseViewSet):
    queryset = Prestamo.objects.select_related("libro", "lector").all()
    serializer_class = PrestamoSerializer
    filterset_fields = ["libro", "lector"]