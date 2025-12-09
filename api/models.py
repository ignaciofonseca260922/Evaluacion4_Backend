from django.db import models
from django.contrib.auth.models import User

# --- 1. Modelo de Categoría ---
# Necesario para el filtro por categoría exigido en la rúbrica
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nombre Categoría")

    def __str__(self):
        return self.name

# --- 2. Modelo de Producto ---
# Exige filtros por precio, categoría y popularidad
class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200, verbose_name="Nombre Producto")
    description = models.TextField(verbose_name="Descripción", blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio")
    popularity = models.IntegerField(default=0, verbose_name="Popularidad (0-10)") # Filtro clave
    stock = models.IntegerField(default=10, verbose_name="Stock disponible")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - ${self.price}"

# --- 3. Carrito de Compras (Persistente) ---
# La rúbrica pide "carrito persistente". Usamos OneToOneField con User.
class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Carrito de {self.user.username}"

# --- 4. Items del Carrito ---
# Tabla intermedia para saber qué productos y cuántos hay en el carrito
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, verbose_name="Cantidad")

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

# --- 5. Pedido (Orden de Compra) ---
# Representa la compra finalizada
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=True, verbose_name="Pagado")

    def __str__(self):
        return f"Pedido #{self.id} - {self.user.username}"