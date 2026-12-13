from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ValidationError
from django.shortcuts import render, get_object_or_404, redirect
from .forms import PedidoForm, RegistroForm
from .models import Juego, Categoria, Pedido
from .reglas import crear_pedido

def inicio(request):
    juegos = Juego.objects.filter(disponible=True)
    categorias = Categoria.objects.all()
    query = request.GET.get('q', '')
    cat_id = request.GET.get('categoria', '')

    if query:
        juegos = juegos.filter(nombre__icontains=query)
    if cat_id:
        juegos = juegos.filter(categoria_id=cat_id)

    return render(request, 'catalogo/inicio.html', {
        'juegos': juegos,
        'categorias': categorias,
        'query': query,
        'cat_seleccionada': cat_id,
    })

def detalle_juego(request, juego_id):
    juego = get_object_or_404(Juego, id=juego_id, disponible=True)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        form = PedidoForm(request.POST, juego=juego)
        if juego.stock > 0 and form.is_valid():
            try:
                pedido = crear_pedido(
                    request.user,
                    juego,
                    form.cleaned_data['telefono'],
                    form.cleaned_data['cantidad'],
                )
            except ValidationError as error:
                form.add_error('cantidad', error)
            else:
                return redirect('comprobante', codigo=pedido.codigo)
    else:
        form = PedidoForm(juego=juego)

    return render(request, 'catalogo/detalle.html', {'juego': juego, 'form': form})

@login_required
def comprobante(request, codigo):
    pedido = get_object_or_404(Pedido, codigo=codigo, usuario=request.user)
    return render(request, 'catalogo/comprobante.html', {'pedido': pedido})

def registro(request):
    if request.user.is_authenticated:
        return redirect('inicio')
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            return redirect('inicio')
    else:
        form = RegistroForm()
    return render(request, 'catalogo/registro.html', {'form': form})

@login_required
def mis_pedidos(request):
    pedidos = (Pedido.objects
               .filter(usuario=request.user)
               .select_related('juego')
               .order_by('-fecha_hora'))
    return render(request, 'catalogo/mis_pedidos.html', {'pedidos': pedidos})