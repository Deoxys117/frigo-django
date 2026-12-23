import json
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from inventario.models import Lote
from usuarios.permisos import RolRequeridoMixin
from .forms import ClienteForm, MetodoPagoForm, PromocionForm, VentaForm
from .models import Cliente, DetalleVenta, MetodoPago, Promocion, Venta


class VentasMixin(RolRequeridoMixin):
    roles_permitidos = ['ADMIN', 'VENDEDOR']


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


class BaseDeleteProtegidoView(VentasMixin, DeleteView):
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
                f'No se puede eliminar este {self.entidad.lower()} porque tiene ventas asociadas.'
            )
            return redirect(self.success_url)


# ---------------- CLIENTES ----------------
class ClienteListView(VentasMixin, ListView):
    model = Cliente
    template_name = 'ventas/cliente_list.html'
    context_object_name = 'clientes'

    def get_queryset(self):
        return Cliente.objects.annotate(total_ventas=Count('ventas'))


class ClienteCreateView(VentasMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('ventas:cliente_list')
    success_message = 'Cliente registrado correctamente.'
    titulo = 'Nuevo Cliente'
    subtitulo = 'Registra un cliente minorista o mayorista del frigorífico'
    cancel_url = 'ventas:cliente_list'


class ClienteUpdateView(VentasMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('ventas:cliente_list')
    success_message = 'Cliente actualizado correctamente.'
    titulo = 'Editar Cliente'
    subtitulo = 'Actualiza los datos de contacto o tipo de cliente'
    cancel_url = 'ventas:cliente_list'
    texto_boton = 'Actualizar'


class ClienteDeleteView(BaseDeleteProtegidoView):
    model = Cliente
    success_url = reverse_lazy('ventas:cliente_list')
    entidad = 'Cliente'
    cancel_url = 'ventas:cliente_list'


# ---------------- MÉTODOS DE PAGO ----------------
class MetodoPagoListView(VentasMixin, ListView):
    model = MetodoPago
    template_name = 'ventas/metodopago_list.html'
    context_object_name = 'metodos'


class MetodoPagoCreateView(VentasMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = MetodoPago
    form_class = MetodoPagoForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('ventas:metodopago_list')
    success_message = 'Método de pago creado correctamente.'
    titulo = 'Nuevo Método de Pago'
    subtitulo = 'Habilita una forma de pago para facturación'
    cancel_url = 'ventas:metodopago_list'


class MetodoPagoUpdateView(VentasMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = MetodoPago
    form_class = MetodoPagoForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('ventas:metodopago_list')
    success_message = 'Método de pago actualizado correctamente.'
    titulo = 'Editar Método de Pago'
    subtitulo = 'Actualiza la descripción o estado del método de pago'
    cancel_url = 'ventas:metodopago_list'
    texto_boton = 'Actualizar'


class MetodoPagoDeleteView(BaseDeleteProtegidoView):
    model = MetodoPago
    success_url = reverse_lazy('ventas:metodopago_list')
    entidad = 'Método de Pago'
    cancel_url = 'ventas:metodopago_list'


# ---------------- PROMOCIONES ----------------
class PromocionListView(VentasMixin, ListView):
    model = Promocion
    template_name = 'ventas/promocion_list.html'
    context_object_name = 'promociones'

    def get_queryset(self):
        return Promocion.objects.prefetch_related('productos')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['hoy'] = timezone.localdate()
        return context


class PromocionCreateView(VentasMixin, SuccessMessageMixin, BaseFormContextMixin, CreateView):
    model = Promocion
    form_class = PromocionForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('ventas:promocion_list')
    success_message = 'Promoción registrada correctamente.'
    titulo = 'Nueva Promoción'
    subtitulo = 'Configura descuentos por vigencia para productos seleccionados'
    cancel_url = 'ventas:promocion_list'


class PromocionUpdateView(VentasMixin, SuccessMessageMixin, BaseFormContextMixin, UpdateView):
    model = Promocion
    form_class = PromocionForm
    template_name = 'partials/form_generico.html'
    success_url = reverse_lazy('ventas:promocion_list')
    success_message = 'Promoción actualizada correctamente.'
    titulo = 'Editar Promoción'
    subtitulo = 'Modifica porcentaje de descuento, fechas o productos incluidos'
    cancel_url = 'ventas:promocion_list'
    texto_boton = 'Actualizar'


class PromocionDeleteView(BaseDeleteProtegidoView):
    model = Promocion
    success_url = reverse_lazy('ventas:promocion_list')
    entidad = 'Promoción'
    cancel_url = 'ventas:promocion_list'


# ---------------- VENTAS Y FACTURACIÓN ----------------
def generar_numero_factura():
    anio = timezone.localdate().year
    correlativo = Venta.objects.count() + 1
    numero = f'FAC-{anio}-{correlativo:04d}'
    while Venta.objects.filter(numero_factura=numero).exists():
        correlativo += 1
        numero = f'FAC-{anio}-{correlativo:04d}'
    return numero


def obtener_lotes_facturables():
    hoy = timezone.localdate()
    promos_activas = Promocion.objects.filter(
        activa=True,
        fecha_inicio__lte=hoy,
        fecha_fin__gte=hoy,
    ).prefetch_related('productos')

    promo_por_producto = {}
    for promo in promos_activas:
        for prod in promo.productos.all():
            actual = promo_por_producto.get(prod.id)
            if not actual or promo.porcentaje_descuento > actual['porcentaje']:
                promo_por_producto[prod.id] = {
                    'porcentaje': promo.porcentaje_descuento,
                    'nombre': promo.nombre,
                }

    lotes = Lote.objects.select_related('producto', 'camara_fria').filter(
        cantidad_actual__gt=0,
        producto__activo=True,
        fecha_caducidad__gte=hoy,
    ).order_by('producto__nombre', 'fecha_caducidad')

    lotes_data = []
    for lote in lotes:
        promo = promo_por_producto.get(lote.producto_id)
        lotes_data.append({
            'id': lote.id,
            'codigo_lote': lote.codigo_lote,
            'producto_id': lote.producto_id,
            'producto_codigo': lote.producto.codigo,
            'producto_nombre': lote.producto.nombre,
            'unidad': lote.producto.get_unidad_medida_display(),
            'precio_unitario': str(lote.producto.precio_unitario),
            'stock': str(lote.cantidad_actual),
            'camara': lote.camara_fria.nombre,
            'caducidad': lote.fecha_caducidad.strftime('%d/%m/%Y'),
            'promo_porcentaje': str(promo['porcentaje']) if promo else '0.00',
            'promo_nombre': promo['nombre'] if promo else '',
        })
    return lotes_data


class VentaListView(VentasMixin, ListView):
    model = Venta
    template_name = 'ventas/venta_list.html'
    context_object_name = 'ventas'

    def get_queryset(self):
        return Venta.objects.select_related('cliente', 'usuario', 'metodo_pago')


class VentaCreateView(VentasMixin, View):
    template_name = 'ventas/venta_form.html'

    def get(self, request):
        form = VentaForm(initial={'numero_factura': generar_numero_factura()})
        return render(request, self.template_name, {
            'form': form,
            'lotes_data': obtener_lotes_facturables(),
        })

    def post(self, request):
        form = VentaForm(request.POST)
        detalles_raw = request.POST.get('detalles_json', '[]')

        try:
            detalles_input = json.loads(detalles_raw)
            if not isinstance(detalles_input, list) or not detalles_input:
                raise ValidationError('Debes agregar al menos un producto/lote a la factura.')
        except (json.JSONDecodeError, ValidationError) as exc:
            msg = exc.message if isinstance(exc, ValidationError) else 'Error al leer los productos de la venta.'
            messages.error(request, msg)
            return render(request, self.template_name, {
                'form': form,
                'lotes_data': obtener_lotes_facturables(),
            })

        if not form.is_valid():
            messages.error(request, 'Revisa los datos del formulario antes de facturar.')
            return render(request, self.template_name, {
                'form': form,
                'lotes_data': obtener_lotes_facturables(),
            })

        hoy = timezone.localdate()
        tasa_iva = form.get_tasa_iva_decimal()

        try:
            with transaction.atomic():
                venta = form.save(commit=False)
                venta.usuario = request.user
                venta.subtotal = Decimal('0.00')
                venta.iva = Decimal('0.00')
                venta.total = Decimal('0.00')
                venta.save()

                subtotal_venta = Decimal('0.00')

                for item in detalles_input:
                    try:
                        lote_id = int(item.get('lote_id'))
                        cantidad = Decimal(str(item.get('cantidad', '0'))).quantize(Decimal('0.01'))
                        descuento = Decimal(str(item.get('descuento', '0'))).quantize(Decimal('0.01'))
                    except (TypeError, ValueError, InvalidOperation):
                        raise ValidationError('Uno de los artículos tiene cantidades o descuentos inválidos.')

                    if cantidad <= Decimal('0.00'):
                        raise ValidationError('La cantidad a vender debe ser mayor a 0.')
                    if descuento < Decimal('0.00'):
                        raise ValidationError('El descuento no puede ser negativo.')

                    try:
                        lote = Lote.objects.select_for_update().select_related('producto').get(pk=lote_id)
                    except Lote.DoesNotExist:
                        raise ValidationError('Uno de los lotes seleccionados ya no existe.')

                    if lote.fecha_caducidad < hoy:
                        raise ValidationError(
                            f'El lote {lote.codigo_lote} ({lote.producto.nombre}) ya está caducado.'
                        )
                    if cantidad > lote.cantidad_actual:
                        raise ValidationError(
                            f'Stock insuficiente en el lote {lote.codigo_lote}. Disponible: {lote.cantidad_actual}.'
                        )

                    precio_unitario = lote.producto.precio_unitario
                    bruto = (cantidad * precio_unitario).quantize(Decimal('0.01'))
                    if descuento > bruto:
                        raise ValidationError(
                            f'El descuento en {lote.producto.nombre} supera el monto de la línea.'
                        )

                    detalle = DetalleVenta.objects.create(
                        venta=venta,
                        producto=lote.producto,
                        lote=lote,
                        cantidad=cantidad,
                        precio_unitario=precio_unitario,
                        descuento=descuento,
                    )

                    lote.cantidad_actual = (lote.cantidad_actual - cantidad).quantize(Decimal('0.01'))
                    lote.save(update_fields=['cantidad_actual'])

                    subtotal_venta += detalle.subtotal

                venta.subtotal = subtotal_venta.quantize(Decimal('0.01'))
                venta.iva = (venta.subtotal * tasa_iva).quantize(Decimal('0.01'))
                venta.total = (venta.subtotal + venta.iva).quantize(Decimal('0.01'))
                venta.save(update_fields=['subtotal', 'iva', 'total'])

        except ValidationError as exc:
            messages.error(request, exc.message)
            return render(request, self.template_name, {
                'form': form,
                'lotes_data': obtener_lotes_facturables(),
            })

        messages.success(request, f'Factura {venta.numero_factura} emitida y stock actualizado.')
        return redirect('ventas:venta_detail', pk=venta.pk)


class VentaDetailView(VentasMixin, DetailView):
    model = Venta
    template_name = 'ventas/venta_detail.html'
    context_object_name = 'venta'

    def get_queryset(self):
        return Venta.objects.select_related(
            'cliente', 'usuario', 'metodo_pago'
        ).prefetch_related('detalles__producto', 'detalles__lote')


class VentaAnularView(VentasMixin, View):
    def post(self, request, pk):
        with transaction.atomic():
            venta = get_object_or_404(Venta.objects.select_for_update(), pk=pk)
            if venta.estado == 'ANULADA':
                messages.warning(request, f'La factura {venta.numero_factura} ya estaba anulada.')
                return redirect('ventas:venta_detail', pk=venta.pk)

            for detalle in venta.detalles.all():
                lote = Lote.objects.select_for_update().get(pk=detalle.lote_id)
                lote.cantidad_actual = (lote.cantidad_actual + detalle.cantidad).quantize(Decimal('0.01'))
                lote.save(update_fields=['cantidad_actual'])

            venta.estado = 'ANULADA'
            venta.save(update_fields=['estado'])

        messages.success(request, f'Factura {venta.numero_factura} anulada y stock devuelto a inventario.')
        return redirect('ventas:venta_detail', pk=venta.pk)