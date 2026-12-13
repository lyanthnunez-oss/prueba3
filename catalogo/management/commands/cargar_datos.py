from io import BytesIO

from django.contrib.auth.models import Group, User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from catalogo.models import Categoria, Juego, Pedido
from catalogo.reglas import crear_pedido

CLAVE = 'Inacap.2026'

JUEGOS = [
    ('Catan', 'Estrategia', 'Comercia y construye en la isla de Catan.', 29990, '3 a 4', 10, 12, '#b45f06'),
    ('Carcassonne', 'Estrategia', 'Coloca losetas y construye ciudades medievales.', 24990, '2 a 5', 8, 7, '#38761d'),
    ('Dixit', 'Familiar', 'Cuenta historias a partir de ilustraciones.', 27990, '3 a 6', 6, 8, '#674ea7'),
    ('Uno', 'Cartas', 'El clásico juego de cartas de colores.', 7990, '2 a 10', 20, 7, '#cc0000'),
    ('Dobble', 'Cartas', 'Encuentra el símbolo repetido lo más rápido posible.', 12990, '2 a 8', 15, 6, '#1155cc'),
    ('Jenga', 'Familiar', 'Saca bloques sin derribar la torre.', 14990, '1 a 8', 12, 6, '#7f6000'),
]


def crear_imagen(texto, color):
    imagen = Image.new('RGB', (600, 400), color)
    dibujo = ImageDraw.Draw(imagen)
    dibujo.text((30, 190), texto, fill='white')
    buffer = BytesIO()
    imagen.save(buffer, 'PNG')
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = 'Carga usuarios, grupo, juegos y pedidos de prueba'

    def handle(self, *args, **options):
        grupo = self.crear_grupo()
        self.crear_usuario('admin', 'Admin', True, True, None)
        self.crear_usuario('bodega', 'Bodega', True, False, grupo)
        cliente1 = self.crear_usuario('cliente1', 'Cliente1', False, False, None)
        cliente2 = self.crear_usuario('cliente2', 'Cliente2', False, False, None)
        self.crear_juegos()
        Pedido.objects.filter(usuario__isnull=True).update(usuario=cliente1)
        for cliente in (cliente1, cliente2):
            self.completar_pedidos(cliente)
        self.stdout.write(self.style.SUCCESS('Datos cargados'))

    def crear_grupo(self):
        if not Group.objects.filter(name='Bodega').exists():
            Group.objects.filter(name='Bogeda').update(name='Bodega')
        grupo, _ = Group.objects.get_or_create(name='Bodega')
        return grupo

    def crear_usuario(self, username, nombre, staff, superusuario, grupo):
        usuario, _ = User.objects.get_or_create(username=username)
        usuario.first_name = nombre
        usuario.email = username + '@ejemplo.cl'
        usuario.is_staff = staff
        usuario.is_superuser = superusuario
        usuario.is_active = True
        usuario.set_password(CLAVE)
        usuario.save()
        if grupo:
            usuario.groups.add(grupo)
        return usuario

    def crear_juegos(self):
        for nombre, categoria, descripcion, precio, jugadores, stock, edad, color in JUEGOS:
            if Juego.objects.filter(nombre=nombre).exists():
                continue
            cat, _ = Categoria.objects.get_or_create(nombre=categoria)
            juego = Juego(
                nombre=nombre,
                descripcion=descripcion,
                categoria=cat,
                precio=precio,
                cantidad_jugadores=jugadores,
                edad_minima=edad,
                stock=stock,
                disponible=True,
            )
            juego.imagen.save(nombre.lower() + '.png', crear_imagen(nombre, color), save=False)
            juego.save()

    def completar_pedidos(self, cliente):
        faltan = 2 - Pedido.objects.filter(usuario=cliente).count()
        juegos = Juego.objects.filter(disponible=True, stock__gte=1).order_by('id')
        for juego in list(juegos)[:max(faltan, 0)]:
            crear_pedido(cliente, juego, '+56911112222', 1)