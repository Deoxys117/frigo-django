from django.urls import path
from . import views

app_name = 'ventas'

urlpatterns = [
    # Clientes
    path('clientes/', views.ClienteListView.as_view(), name='cliente_list'),
    path('clientes/nuevo/', views.ClienteCreateView.as_view(), name='cliente_create'),
    path('clientes/<int:pk>/editar/', views.ClienteUpdateView.as_view(), name='cliente_update'),
    path('clientes/<int:pk>/eliminar/', views.ClienteDeleteView.as_view(), name='cliente_delete'),

    # Métodos de Pago
    path('metodos-pago/', views.MetodoPagoListView.as_view(), name='metodopago_list'),
    path('metodos-pago/nuevo/', views.MetodoPagoCreateView.as_view(), name='metodopago_create'),
    path('metodos-pago/<int:pk>/editar/', views.MetodoPagoUpdateView.as_view(), name='metodopago_update'),
    path('metodos-pago/<int:pk>/eliminar/', views.MetodoPagoDeleteView.as_view(), name='metodopago_delete'),

    # Promociones
    path('promociones/', views.PromocionListView.as_view(), name='promocion_list'),
    path('promociones/nueva/', views.PromocionCreateView.as_view(), name='promocion_create'),
    path('promociones/<int:pk>/editar/', views.PromocionUpdateView.as_view(), name='promocion_update'),
    path('promociones/<int:pk>/eliminar/', views.PromocionDeleteView.as_view(), name='promocion_delete'),

    # Facturación y Ventas
    path('facturas/', views.VentaListView.as_view(), name='venta_list'),
    path('facturas/nueva/', views.VentaCreateView.as_view(), name='venta_create'),
    path('facturas/<int:pk>/', views.VentaDetailView.as_view(), name='venta_detail'),
    path('facturas/<int:pk>/anular/', views.VentaAnularView.as_view(), name='venta_anular'),
]