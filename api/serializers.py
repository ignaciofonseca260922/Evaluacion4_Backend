from rest_framework import serializers
from .models import Category, Product, Cart, CartItem, Order

# 1. Serializer para Categorías
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

# 2. Serializer para Productos
class ProductSerializer(serializers.ModelSerializer):
    # Campo extra para mostrar el nombre de la categoría, no solo su ID
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = '__all__'

# 3. Serializer para los Ítems del Carrito (Detalle)
class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    price = serializers.DecimalField(source='product.price', max_digits=10, decimal_places=2, read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_name', 'quantity', 'price', 'subtotal']

    # Calcula precio x cantidad para este ítem
    def get_subtotal(self, obj):
        return obj.quantity * obj.product.price

# 4. Serializer para el Carrito Completo
class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    cart_total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'user', 'items', 'cart_total']
    
    # Suma todos los subtotales para dar el total final del carrito
    def get_cart_total(self, obj):
        total = sum(item.quantity * item.product.price for item in obj.items.all())
        return total

# 5. Serializer para Pedidos (Checkout)
class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'
        # Estos campos no se deben editar manualmente, se calculan solos
        read_only_fields = ['user', 'total_price', 'is_paid', 'created_at']