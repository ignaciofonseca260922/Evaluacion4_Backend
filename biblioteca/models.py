from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.db.models import Q

class Comuna(models.Model):
    codigo = models.CharField(max_length=5, unique=True)
    nombre = models.CharField(max_length=120)
    def __str__(self): 
        return f"{self.nombre} ({self.codigo})"

class Nacionalidad(models.Model):
    pais = models.CharField(max_length=120)
    nacionalidad = models.CharField(max_length=120)
    def __str__(self): 
        return f"{self.nacionalidad} - {self.pais}"

class Direccion(models.Model):
    comuna = models.ForeignKey(Comuna, on_delete=models.PROTECT, related_name='direcciones')
    calle = models.CharField(max_length=200)
    numero = models.CharField(max_length=10)
    departamento = models.CharField(max_length=20, blank=True)
    def __str__(self):
        dep = f", Depto {self.departamento}" if self.departamento else ""
        return f"{self.calle} #{self.numero}{dep}, {self.comuna}"

class Biblioteca(models.Model):
    nombre = models.CharField(max_length=200)
    direccion = models.ForeignKey(Direccion, on_delete=models.PROTECT, related_name='bibliotecas')
    def __str__(self): 
        return self.nombre

class Autor(models.Model):
    nombre = models.CharField(max_length=200)
    nacionalidad = models.ForeignKey(Nacionalidad, on_delete=models.SET_NULL, null=True, related_name='autores')
    bio = models.TextField(blank=True)
    def __str__(self): 
        return self.nombre

class Libro(models.Model):
    titulo = models.CharField(max_length=255)
    autor = models.ForeignKey(Autor, on_delete=models.PROTECT, related_name='libros')
    paginas = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    copias = models.PositiveIntegerField(default=1, validators=[MinValueValidator(0)])
    biblioteca = models.ForeignKey(Biblioteca, on_delete=models.CASCADE, related_name='libros')
    habilitado = models.BooleanField(default=True)
    def __str__(self): 
        return self.titulo
    @property
    def disponibles(self) -> int:
        prestados = self.prestamos.filter(fecha_entrega__isnull=True).count()
        return max(self.copias - prestados, 0)

class Lector(models.Model):
    rut = models.PositiveIntegerField(unique=True)
    digito_verificador = models.CharField(max_length=1)
    nombre = models.CharField(max_length=200)
    direccion = models.ForeignKey(Direccion, on_delete=models.PROTECT, related_name='lectores')
    biblioteca = models.ForeignKey(Biblioteca, on_delete=models.CASCADE, related_name='lectores')
    habilitado = models.BooleanField(default=True)
    def __str__(self): 
        return f"{self.nombre} ({self.rut}-{self.digito_verificador})"

class Prestamo(models.Model):
    libro = models.ForeignKey(Libro, on_delete=models.PROTECT, related_name='prestamos')
    lector = models.ForeignKey(Lector, on_delete=models.PROTECT, related_name='prestamos')
    fecha_prestamo = models.DateTimeField(default=timezone.now)
    plazo_devolucion = models.DateTimeField()
    fecha_entrega = models.DateTimeField(null=True, blank=True)
    class Meta:
        # Impide más de un préstamo "abierto" del mismo libro al mismo lector
        constraints = [
            models.UniqueConstraint(
                fields=['libro', 'lector'],
                condition=Q(fecha_entrega__isnull=True),
                name='prestamo_unico_abierto_libro_lector'
            )
        ]
    def __str__(self): 
        return f"Préstamo {self.id} - {self.libro} a {self.lector}"
