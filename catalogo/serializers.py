from rest_framework import serializers
from .models import Categoria, Juego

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