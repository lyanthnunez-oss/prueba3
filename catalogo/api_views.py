from rest_framework import mixins, viewsets
from .models import Categoria, Juego
from .serializers import CategoriaSerializer, JuegoSerializer

class CategoriaViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    http_method_names = ['get', 'head', 'options']

class JuegoViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = JuegoSerializer
    http_method_names = ['get', 'head', 'options']

    def get_queryset(self):
        return Juego.objects.select_related('categoria').filter(disponible=True).order_by('id')