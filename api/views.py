from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

# Importamos nuestros modelos y serializers
from .models import Category, Product, Cart, CartItem, Order
from .serializers import (
    CategorySerializer, ProductSerializer, 
    CartSerializer, CartItemSerializer, OrderSerializer
)

# --- 1. Vista de Categorías ---
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    # Cualquiera puede ver las categorías, pero solo admin puede crear/editar
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

# --- 2. Vista de Productos (Con Filtros) ---
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    # Configuración de Búsqueda y Ordenamiento (Rúbrica Nivel 3)
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description'] # Buscar por nombre
    ordering_fields = ['price', 'popularity'] # Permitir ordenar por precio y popularidad

    # Filtro manual personalizado (Precio y Categoría)
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Obtener parámetros de la URL (ej: ?category=1&min_price=5000)
        category_id = self.request.query_params.get('category')
        min_price = self.request.query_params.get('min_price')
        
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
            
        return queryset

# --- 3. Vista del Carrito de Compras (Lógica Compleja) ---
class CartViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated] # Solo usuarios logueados

    # Ver el carrito
    def list(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    # Acción para agregar productos: POST /api/cart/add_item/
    @action(detail=False, methods=['post'])
    def add_item(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        
        # Validar datos de entrada
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))

        if not product_id:
            return Response({'error': 'Se requiere product_id'}, status=status.HTTP_400_BAD_REQUEST)

        product = get_object_or_404(Product, id=product_id)

        # Crear o actualizar el item en el carrito
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        
        if not created:
            item.quantity += quantity # Si ya existe, sumamos la cantidad
        else:
            item.quantity = quantity
            
        item.save()
        return Response({'status': 'Producto agregado al carrito', 'total_items': cart.items.count()})

    # Acción para vaciar carrito: DELETE /api/cart/clear/
    @action(detail=False, methods=['delete'])
    def clear(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart.items.all().delete()
        return Response({'status': 'Carrito vaciado'})

# --- 4. Vista de Pedidos (Checkout) ---
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    # El usuario solo ve SUS propios pedidos
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

    # Crear pedido (Comprar lo que hay en el carrito)
    def create(self, request, *args, **kwargs):
        # 1. Obtener carrito
        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            return Response({'error': 'El carrito está vacío'}, status=status.HTTP_400_BAD_REQUEST)

        if not cart.items.exists():
            return Response({'error': 'No hay items para comprar'}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Calcular total
        total = sum(item.product.price * item.quantity for item in cart.items.all())

        # 3. Crear la Orden
        order = Order.objects.create(
            user=request.user,
            total_price=total,
            is_paid=True # Simulamos que pagó
        )

        # 4. Vaciar el carrito después de la compra
        cart.items.all().delete()

        # 5. Responder con los datos de la orden
        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)