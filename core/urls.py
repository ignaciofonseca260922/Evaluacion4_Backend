from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Configuración de la Documentación
schema_view = get_schema_view(
   openapi.Info(
      title="API Tienda Online - Ignacio",
      default_version='v1',
      description="Documentación Proyecto 8",
      contact=openapi.Contact(email="ignacio@tienda.cl"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # ESTAS SON LAS LÍNEAS IMPORTANTES:
    path('accounts/', include('accounts.urls')),  # Para el Login
    path('api/', include('api.urls')),            # Para la Tienda (NO biblioteca)
    
    # Documentación
    path('docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]