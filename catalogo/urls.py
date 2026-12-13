from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('juego/<int:juego_id>/', views.detalle_juego, name='detalle_juego'),
    path('comprobante/<str:codigo>/', views.comprobante, name='comprobante'),
    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(template_name='catalogo/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
]