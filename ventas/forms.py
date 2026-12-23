from decimal import Decimal
from django import forms
from inventario.forms import EstiloFormMixin
from inventario.models import Producto
from .models import Cliente, MetodoPago, Promocion, Venta


class ClienteForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['identificacion', 'nombre', 'tipo_cliente', 'telefono', 'email', 'direccion']
        widgets = {
            'identificacion': forms.TextInput(attrs={'placeholder': 'Cédula (10) o RUC (13 dígitos)'}),
            'nombre': forms.TextInput(attrs={'placeholder': 'Nombre completo o razón social'}),
            'telefono': forms.TextInput(attrs={'placeholder': 'Ej. 0991234567'}),
            'email': forms.EmailInput(attrs={'placeholder': 'cliente@correo.com'}),
            'direccion': forms.TextInput(attrs={'placeholder': 'Dirección de entrega o facturación'}),
        }

    def clean_identificacion(self):
        identificacion = self.cleaned_data['identificacion'].strip()
        if not identificacion.isdigit():
            raise forms.ValidationError('La cédula o RUC debe contener únicamente números.')
        if len(identificacion) not in (10, 13):
            raise forms.ValidationError('Ingresa 10 dígitos para cédula o 13 dígitos para RUC.')
        return identificacion

    def clean_nombre(self):
        return self.cleaned_data['nombre'].strip()


class MetodoPagoForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = MetodoPago
        fields = ['nombre', 'descripcion', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej. Efectivo, Transferencia, Tarjeta'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Detalles o instrucciones de pago'}),
        }

    def clean_nombre(self):
        return self.cleaned_data['nombre'].strip()


class PromocionForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = Promocion
        fields = [
            'nombre', 'porcentaje_descuento', 'fecha_inicio',
            'fecha_fin', 'productos', 'descripcion', 'activa'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej. Promo Fin de Semana Parrillero'}),
            'porcentaje_descuento': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01', 'max': '100.00'}),
            'fecha_inicio': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'fecha_fin': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Condiciones de la promoción'}),
        }
        help_texts = {
            'productos': 'Mantén presionada la tecla Ctrl para seleccionar varios productos.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['productos'].queryset = Producto.objects.filter(activo=True)

    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')
        if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
            self.add_error('fecha_fin', 'La fecha de finalización no puede ser anterior a la fecha de inicio.')
        return cleaned_data


class VentaForm(EstiloFormMixin, forms.ModelForm):
    TASAS_IVA = (
        ('0.15', 'IVA 15% (Tarifa general)'),
        ('0.00', 'IVA 0% (Productos en estado natural)'),
    )
    tasa_iva = forms.ChoiceField(
        choices=TASAS_IVA,
        initial='0.15',
        label='Tarifa IVA'
    )

    class Meta:
        model = Venta
        fields = ['numero_factura', 'cliente', 'metodo_pago', 'estado']
        widgets = {
            'numero_factura': forms.TextInput(attrs={'placeholder': 'FAC-2026-0001'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['metodo_pago'].queryset = MetodoPago.objects.filter(activo=True)
        self.fields['estado'].choices = [
            ('COMPLETADA', 'Completada'),
            ('PENDIENTE', 'Pendiente'),
        ]

    def clean_numero_factura(self):
        return self.cleaned_data['numero_factura'].strip().upper()

    def get_tasa_iva_decimal(self):
        return Decimal(self.cleaned_data.get('tasa_iva', '0.15'))