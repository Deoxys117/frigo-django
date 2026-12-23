from datetime import timedelta
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from usuarios.permisos import RolRequeridoMixin
from .forms import (
    CamaraFriaForm, CategoriaForm, LoteForm, ProductoForm, ProveedorForm
)
from .models import CamaraFria, Categoria, Lote, Producto, Proveedor


class InventarioMixin(RolRequeridoMixin):
    roles_permitidos = ['ADMIN', 'BODEGUERO']


class BaseFormContextMixin:
    titulo = ''
    subtitulo = ''
    cancel_url = ''
    texto_boton = 'Guardar'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = self.titulo
        context['subtitulo'] = self.subtitulo
        context['cancel_url'] = reverse_lazy(self.cancel_url)
        context['texto_boton'] = self.texto_boton
        return context


class BaseDeleteProtegidoView(InventarioMixin, DeleteView):
    template_name = 'partials/confirmar_eliminar.html'
    entidad = ''
    cancel_url = ''

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['entidad'] = self.entidad
        context['cancel_url'] = reverse_lazy(self.cancel_url)
        return context

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, f'{self.entidad} eliminado correctamente.')
            return response
        except ProtectedError:
            messages.error(
                self.request,
                f'No se puede eliminar este {self.entidad.lower()} porque tiene registros asociados.'
            )
            return redirect(self.success_url)


# ---------------- CATEGORÍAS ----------------
class CategoriaListView(InventarioMixin, ListView):
    model = Categoria
    template_name = 'inventario/categoria_list.html'
    context_object_name = 'categorias'

    def get_queryset(self):
        return Categoria.objects.annotate(total_productos=Count('productos'))


class CategoriaCreateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:categoria_list')
    success_message = 'Categoría creada correctamente.'
    titulo = 'Nueva Categoría'
    subtitulo = 'Clasifica los cortes y productos del frigorífico'
    cancel_url = 'inventario:categoria_list'


class CategoriaUpdateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:categoria_list')
    success_message = 'Categoría actualizada correctamente.'
    titulo = 'Editar Categoría'
    subtitulo = 'Actualiza los datos de la categoría seleccionada'
    cancel_url = 'inventario:categoria_list'
    texto_boton = 'Actualizar'


class CategoriaDeleteView(BaseDeleteProtegidoView):
    model = Categoria
    success_url = reverse_lazy('inventario:categoria_list')
    entidad = 'Categoría'
    cancel_url = 'inventario:categoria_list'


# ---------------- PROVEEDORES ----------------
class ProveedorListView(InventarioMixin, ListView):
    model = Proveedor
    template_name = 'inventario/proveedor_list.html'
    context_object_name = 'proveedores'


class ProveedorCreateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = Proveedor
    form_class = ProveedorForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:proveedor_list')
    success_message = 'Proveedor registrado correctamente.'
    titulo = 'Nuevo Proveedor'
    subtitulo = 'Registra un proveedor de materia prima o productos cárnicos'
    cancel_url = 'inventario:proveedor_list'


class ProveedorUpdateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = Proveedor
    form_class = ProveedorForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:proveedor_list')
    success_message = 'Proveedor actualizado correctamente.'
    titulo = 'Editar Proveedor'
    subtitulo = 'Modifica la información de contacto o RUC del proveedor'
    cancel_url = 'inventario:proveedor_list'
    texto_boton = 'Actualizar'


class ProveedorDeleteView(BaseDeleteProtegidoView):
    model = Proveedor
    success_url = reverse_lazy('inventario:proveedor_list')
    entidad = 'Proveedor'
    cancel_url = 'inventario:proveedor_list'


# ---------------- CÁMARAS FRÍAS ----------------
class CamaraFriaListView(InventarioMixin, ListView):
    model = CamaraFria
    template_name = 'inventario/camara_list.html'
    context_object_name = 'camaras'

    def get_queryset(self):
        return CamaraFria.objects.annotate(total_lotes=Count('lotes'))


class CamaraFriaCreateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = CamaraFria
    form_class = CamaraFriaForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:camara_list')
    success_message = 'Cámara fría registrada correctamente.'
    titulo = 'Nueva Cámara Fría'
    subtitulo = 'Define la temperatura objetivo y capacidad en kilogramos'
    cancel_url = 'inventario:camara_list'


class CamaraFriaUpdateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = CamaraFria
    form_class = CamaraFriaForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:camara_list')
    success_message = 'Cámara fría actualizada correctamente.'
    titulo = 'Editar Cámara Fría'
    subtitulo = 'Actualiza parámetros térmicos o estado operativo'
    cancel_url = 'inventario:camara_list'
    texto_boton = 'Actualizar'


class CamaraFriaDeleteView(BaseDeleteProtegidoView):
    model = CamaraFria
    success_url = reverse_lazy('inventario:camara_list')
    entidad = 'Cámara Fría'
    cancel_url = 'inventario:camara_list'


# ---------------- PRODUCTOS ----------------
class ProductoListView(InventarioMixin, ListView):
    model = Producto
    template_name = 'inventario/producto_list.html'
    context_object_name = 'productos'

    def get_queryset(self):
        return Producto.objects.select_related('categoria').prefetch_related('proveedores', 'lotes')


class ProductoCreateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:producto_list')
    success_message = 'Producto creado correctamente.'
    titulo = 'Nuevo Producto'
    subtitulo = 'Agrega un corte o artículo al catálogo del frigorífico'
    cancel_url = 'inventario:producto_list'


class ProductoUpdateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:producto_list')
    success_message = 'Producto actualizado correctamente.'
    titulo = 'Editar Producto'
    subtitulo = 'Modifica precio, categoría, proveedores o stock mínimo'
    cancel_url = 'inventario:producto_list'
    texto_boton = 'Actualizar'


class ProductoDeleteView(BaseDeleteProtegidoView):
    model = Producto
    success_url = reverse_lazy('inventario:producto_list')
    entidad = 'Producto'
    cancel_url = 'inventario:producto_list'


# ---------------- LOTES ----------------
class LoteListView(InventarioMixin, ListView):
    model = Lote
    template_name = 'inventario/lote_list.html'
    context_object_name = 'lotes'

    def get_queryset(self):
        return Lote.objects.select_related('producto', 'camara_fria', 'proveedor')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoy = timezone.localdate()
        context['hoy'] = hoy
        context['limite_caducidad'] = hoy + timedelta(days=7)
        return context


class LoteCreateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = Lote
    form_class = LoteForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:lote_list')
    success_message = 'Lote registrado correctamente en inventario.'
    titulo = 'Nuevo Lote de Inventario'
    subtitulo = 'Ingresa mercadería a una cámara fría con control de caducidad'
    cancel_url = 'inventario:lote_list'


class LoteUpdateView(InventarioMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = Lote
    form_class = LoteForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('inventario:lote_list')
    success_message = 'Lote actualizado correctamente.'
    titulo = 'Editar Lote'
    subtitulo = 'Ajusta stock disponible, ubicación de cámara o fecha de caducidad'
    cancel_url = 'inventario:lote_list'
    texto_boton = 'Actualizar'


class LoteDeleteView(BaseDeleteProtegidoView):
    model = Lote
    success_url = reverse_lazy('inventario:lote_list')
    entidad = 'Lote'
    cancel_url = 'inventario:lote_list'


from django.shortcuts import render

# Create your views here.
