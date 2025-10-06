from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TipoDocumentoViewSet, ClienteViewSet

router = DefaultRouter()
router.register(r'tipos-documento', TipoDocumentoViewSet, basename='tipo-documento')
router.register(r'clientes', ClienteViewSet, basename='cliente')

urlpatterns = [
    path('', include(router.urls)),
]