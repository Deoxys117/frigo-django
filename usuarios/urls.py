from django.urls import path
from .views import (
    CustomLoginView,
    CustomLogoutView,
    DashboardView,
    UsuarioCreateView,
    UsuarioDeleteView,
    UsuarioListView,
    UsuarioUpdateView,
)

app_name = 'usuarios'

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),

    # Usuarios y Roles
    path('usuarios/', UsuarioListView.as_view(), name='usuario_list'),
    path('usuarios/nuevo/', UsuarioCreateView.as_view(), name='usuario_create'),
    path('usuarios/<int:pk>/editar/', UsuarioUpdateView.as_view(), name='usuario_update'),
    path('usuarios/<int:pk>/eliminar/', UsuarioDeleteView.as_view(), name='usuario_delete'),
]