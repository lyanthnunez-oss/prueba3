from django.core.exceptions import ValidationError
from django.db import transaction
from .models import Juego, Pedido

def validar_cantidad(juego, cantidad):
    if not juego.disponible:
        raise ValidationError("Este juego no está disponible.")
    if juego.stock <= 0:
        raise ValidationError("Este juego está agotado.")
    if cantidad is None or cantidad < 1 or cantidad > 5:
        raise ValidationError("La cantidad debe estar entre 1 y 5 unidades.")
    if cantidad > juego.stock:
        raise ValidationError(f"Stock insuficiente. Solo quedan {juego.stock} unidades disponibles.")

def crear_pedido(usuario, juego, telefono, cantidad):
    with transaction.atomic():
        juego_bloqueado = Juego.objects.select_for_update().get(pk=juego.pk)
        validar_cantidad(juego_bloqueado, cantidad)
        pedido = Pedido.objects.create(
            usuario=usuario,
            juego=juego_bloqueado,
            nombre_cliente=usuario.get_full_name() or usuario.username,
            correo=usuario.email,
            telefono=telefono,
            cantidad=cantidad,
        )
        juego_bloqueado.stock -= cantidad
        juego_bloqueado.save(update_fields=['stock'])
    return pedido