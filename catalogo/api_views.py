from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from .models import Categoria, Juego, Pedido
from .serializers import CategoriaSerializer, JuegoSerializer, PedidoSerializer


class CategoriaViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    http_method_names = ['get', 'head', 'options']


class JuegoViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    serializer_class = JuegoSerializer
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_permissions(self):
        if self.action == 'partial_update':
            return [IsAdminUser()]
        return [AllowAny()]

    def get_queryset(self):
        queryset = Juego.objects.select_related('categoria').order_by('id')
        usuario = self.request.user
        if not (usuario.is_authenticated and usuario.is_staff):
            queryset = queryset.filter(disponible=True)
        if self.action == 'list':
            categoria = self.request.query_params.get('categoria')
            buscar = self.request.query_params.get('buscar')
            if categoria and categoria.isdigit():
                queryset = queryset.filter(categoria_id=categoria)
            if buscar:
                queryset = queryset.filter(nombre__icontains=buscar)
        return queryset


class PedidoViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    serializer_class = PedidoSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        return (Pedido.objects
                .filter(usuario=self.request.user)
                .select_related('juego')
                .order_by('-fecha_hora'))