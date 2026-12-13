from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import CategoriaViewSet, JuegoViewSet

router = DefaultRouter()
router.register('categorias', CategoriaViewSet, basename='api-categoria')
router.register('juegos', JuegoViewSet, basename='api-juego')

urlpatterns = [
    path('', include(router.urls)),
]