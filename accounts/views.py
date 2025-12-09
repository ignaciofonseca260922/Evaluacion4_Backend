from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate

# --- NUEVO: Importaciones para arreglar Swagger ---
from drf_yasg.utils import swagger_auto_schema
from rest_framework import serializers

# Definimos la forma de los datos para que aparezca la cajita
class UserSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    email = serializers.EmailField(required=False)

# --- VISTA DE REGISTRO ---
@swagger_auto_schema(method='post', request_body=UserSerializer) # <--- Esto dibuja la caja
@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    data = request.data
    try:
        user = User.objects.create_user(
            username=data['username'], 
            password=data['password'],
            email=data.get('email', '')
        )
        token = Token.objects.create(user=user)
        return Response({'token': token.key, 'user_id': user.id}, status=status.HTTP_201_CREATED)
    except Exception as e:
        # Capturamos el error si falta el usuario
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

# --- VISTA DE LOGIN ---
@swagger_auto_schema(method='post', request_body=UserSerializer) # <--- Esto dibuja la caja
@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    user = authenticate(username=username, password=password)
    
    if user:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key}, status=status.HTTP_200_OK)
    
    return Response({'error': 'Credenciales inválidas'}, status=status.HTTP_401_UNAUTHORIZED)