from django.urls import path
from . import views

app_name = 'inventario'

urlpatterns = [
    # Categorías
    path('categorias/', views.CategoriaListView.as_view(), name='categoria_list'),
    path('categorias/nueva/', views.CategoriaCreateView.as_view(), name='categoria_create'),
    path('categorias/<int:pk>/editar/', views.CategoriaUpdateView.as_view(), name='categoria_update'),
    path('categorias/<int:pk>/eliminar/', views.CategoriaDeleteView.as_view(), name='categoria_delete'),

    # Proveedores
    path('proveedores/', views.ProveedorListView.as_view(), name='proveedor_list'),
    path('proveedores/nuevo/', views.ProveedorCreateView.as_view(), name='proveedor_create'),
    path('proveedores/<int:pk>/editar/', views.ProveedorUpdateView.as_view(), name='proveedor_update'),
    path('proveedores/<int:pk>/eliminar/', views.ProveedorDeleteView.as_view(), name='proveedor_delete'),

    # Cámaras Frías
    path('camaras/', views.CamaraFriaListView.as_view(), name='camara_list'),
    path('camaras/nueva/', views.CamaraFriaCreateView.as_view(), name='camara_create'),
    path('camaras/<int:pk>/editar/', views.CamaraFriaUpdateView.as_view(), name='camara_update'),
    path('camaras/<int:pk>/eliminar/', views.CamaraFriaDeleteView.as_view(), name='camara_delete'),

    # Productos
    path('productos/', views.ProductoListView.as_view(), name='producto_list'),
    path('productos/nuevo/', views.ProductoCreateView.as_view(), name='producto_create'),
    path('productos/<int:pk>/editar/', views.ProductoUpdateView.as_view(), name='producto_update'),
    path('productos/<int:pk>/eliminar/', views.ProductoDeleteView.as_view(), name='producto_delete'),

    # Lotes
    path('lotes/', views.LoteListView.as_view(), name='lote_list'),
    path('lotes/nuevo/', views.LoteCreateView.as_view(), name='lote_create'),
    path('lotes/<int:pk>/editar/', views.LoteUpdateView.as_view(), name='lote_update'),
    path('lotes/<int:pk>/eliminar/', views.LoteDeleteView.as_view(), name='lote_delete'),
]