from datetime import timedelta
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import ProtectedError, Sum
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView
from inventario.models import CamaraFria, Categoria, Lote, Producto
from ventas.models import Cliente, Venta
from .forms import UsuarioCreateForm, UsuarioUpdateForm
from .models import Usuario
from .permisos import RolRequeridoMixin


class CustomLoginView(LoginView):
    template_name = 'usuarios/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    pass


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoy = timezone.localdate()
        limite_caducidad = hoy + timedelta(days=7)

        context['total_productos'] = Producto.objects.filter(activo=True).count()
        context['total_clientes'] = Cliente.objects.count()
        context['total_ventas'] = Venta.objects.filter(estado='COMPLETADA').count()
        context['ingresos_totales'] = (
            Venta.objects.filter(estado='COMPLETADA')
            .aggregate(total=Sum('total'))['total'] or Decimal('0.00')
        )

        context['lotes_por_vencer'] = Lote.objects.select_related(
            'producto', 'camara_fria'
        ).filter(
            cantidad_actual__gt=0,
            fecha_caducidad__lte=limite_caducidad
        ).order_by('fecha_caducidad')[:6]

        context['camaras_frias'] = CamaraFria.objects.filter(activa=True)[:5]
        context['ultimas_ventas'] = Venta.objects.select_related(
            'cliente', 'metodo_pago'
        )[:5]

        categorias = Categoria.objects.all()
        context['chart_labels'] = [c.nombre for c in categorias]
        context['chart_data'] = [c.productos.count() for c in categorias]
        return context


# ---------------- GESTIÓN DE USUARIOS Y ROLES ----------------
class AdminSoloMixin(RolRequeridoMixin):
    roles_permitidos = ['ADMIN']


class UsuarioListView(AdminSoloMixin, ListView):
    model = Usuario
    template_name = 'usuarios/usuario_list.html'
    context_object_name = 'usuarios'
    ordering = ['username']


class UsuarioCreateView(AdminSoloMixin, SuccessMessageMixin, CreateView):
    model = Usuario
    form_class = UsuarioCreateForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('usuarios:usuario_list')
    success_message = 'Usuario creado correctamente.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = 'Nuevo Usuario'
        context['subtitulo'] = 'Crea una cuenta y asigna un rol operativo en el sistema'
        context['cancel_url'] = reverse_lazy('usuarios:usuario_list')
        context['texto_boton'] = 'Crear Usuario'
        return context


class UsuarioUpdateView(AdminSoloMixin, SuccessMessageMixin, UpdateView):
    model = Usuario
    form_class = UsuarioUpdateForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('usuarios:usuario_list')
    success_message = 'Usuario actualizado correctamente.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = 'Editar Usuario'
        context['subtitulo'] = 'Actualiza datos, rol o restablece la contraseña'
        context['cancel_url'] = reverse_lazy('usuarios:usuario_list')
        context['texto_boton'] = 'Actualizar'
        return context

    def form_valid(self, form):
        if form.instance == self.request.user and not form.cleaned_data.get('is_active'):
            form.instance.is_active = True
            messages.warning(self.request, 'No puedes desactivar tu propia cuenta activa.')
        return super().form_valid(form)


class UsuarioDeleteView(AdminSoloMixin, DeleteView):
    model = Usuario
    template_name = 'partials/confirmar_eliminar.html'
    success_url = reverse_lazy('usuarios:usuario_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['entidad'] = 'Usuario'
        context['cancel_url'] = reverse_lazy('usuarios:usuario_list')
        return context

    def form_valid(self, form):
        if self.get_object() == self.request.user:
            messages.error(self.request, 'No puedes eliminar tu propia cuenta mientras tienes sesión iniciada.')
            return redirect(self.success_url)
        try:
            response = super().form_valid(form)
            messages.success(self.request, 'Usuario eliminado correctamente.')
            return response
        except ProtectedError:
            messages.error(
                self.request,
                'No se puede eliminar este usuario porque tiene ventas registradas. Desactívalo en su lugar.'
            )
            return redirect(self.success_url)