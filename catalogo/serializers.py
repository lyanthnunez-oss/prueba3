from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .models import Categoria, Juego, Pedido
from .reglas import crear_pedido, validar_cantidad

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']

class JuegoSerializer(serializers.ModelSerializer):
    categoria_id = serializers.IntegerField(read_only=True)
    categoria = serializers.CharField(source='categoria.nombre', read_only=True)
    agotado = serializers.SerializerMethodField()
    imagen = serializers.ImageField(read_only=True)

    class Meta:
        model = Juego
        fields = [
            'id', 'nombre', 'descripcion', 'categoria_id', 'categoria', 'precio',
            'cantidad_jugadores', 'edad_minima', 'stock', 'disponible', 'agotado', 'imagen',
        ]
        read_only_fields = ['nombre', 'descripcion', 'cantidad_jugadores', 'edad_minima']

    def get_agotado(self, obj):
        return obj.stock == 0

class PedidoSerializer(serializers.ModelSerializer):
    juego = serializers.PrimaryKeyRelatedField(queryset=Juego.objects.all())
    juego_nombre = serializers.CharField(source='juego.nombre', read_only=True)
    total = serializers.ReadOnlyField()

    class Meta:
        model = Pedido
        fields = [
            'id', 'codigo', 'juego', 'juego_nombre', 'nombre_cliente', 'correo',
            'telefono', 'cantidad', 'total', 'fecha_hora',
        ]
        read_only_fields = ['id', 'codigo', 'nombre_cliente', 'correo', 'fecha_hora']

    def validate(self, attrs):
        try:
            validar_cantidad(attrs['juego'], attrs['cantidad'])
        except DjangoValidationError as error:
            raise serializers.ValidationError({'cantidad': error.messages})
        return attrs

    def create(self, validated_data):
        usuario = self.context['request'].user
        try:
            return crear_pedido(
                usuario,
                validated_data['juego'],
                validated_data['telefono'],
                validated_data['cantidad'],
            )
        except DjangoValidationError as error:
            raise serializers.ValidationError({'cantidad': error.messages})