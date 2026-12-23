from decimal import Decimal
from django import forms
from django.utils import timezone
from .models import CamaraFria, Categoria, Lote, Producto, Proveedor


class EstiloFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = 'custom-control-input'
            elif isinstance(widget, forms.SelectMultiple):
                widget.attrs['class'] = 'form-control'
                widget.attrs['size'] = '4'
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = 'custom-select'
            else:
                widget.attrs['class'] = 'form-control'


class CategoriaForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej. Cortes de Res'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Descripción breve de la categoría'}),
        }

    def clean_nombre(self):
        return self.cleaned_data['nombre'].strip()


class ProveedorForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ['nombre', 'ruc', 'telefono', 'email', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej. Frigorífico Nacional S.A.'}),
            'ruc': forms.TextInput(attrs={'placeholder': '13 dígitos (o cédula de 10)'}),
            'telefono': forms.TextInput(attrs={'placeholder': 'Ej. 0991234567'}),
            'email': forms.EmailInput(attrs={'placeholder': 'contacto@proveedor.com'}),
            'direccion': forms.TextInput(attrs={'placeholder': 'Dirección principal'}),
        }

    def clean_ruc(self):
        ruc = self.cleaned_data['ruc'].strip()
        if not ruc.isdigit():
            raise forms.ValidationError('El RUC/Cédula debe contener únicamente números.')
        if len(ruc) not in (10, 13):
            raise forms.ValidationError('El RUC debe tener 13 dígitos (o 10 si es cédula).')
        return ruc

    def clean_telefono(self):
        telefono = self.cleaned_data['telefono'].strip()
        digitos = [c for c in telefono if c.isdigit()]
        if len(digitos) < 7:
            raise forms.ValidationError('Ingresa un número de teléfono válido (mínimo 7 dígitos).')
        return telefono


class CamaraFriaForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = CamaraFria
        fields = ['nombre', 'temperatura_objetivo', 'capacidad_kg', 'ubicacion', 'activa']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej. Cámara Congelación #1'}),
            'temperatura_objetivo': forms.NumberInput(attrs={'step': '0.5', 'placeholder': '-18.00'}),
            'capacidad_kg': forms.NumberInput(attrs={'step': '0.01', 'placeholder': '1500.00'}),
            'ubicacion': forms.TextInput(attrs={'placeholder': 'Ej. Bodega Norte - Pasillo A'}),
        }

    def clean_temperatura_objetivo(self):
        temp = self.cleaned_data['temperatura_objetivo']
        if temp < Decimal('-40.00') or temp > Decimal('15.00'):
            raise forms.ValidationError(
                'La temperatura debe estar entre -40 °C y 15 °C para conservar cadena de frío.'
            )
        return temp


class ProductoForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            'codigo', 'nombre', 'categoria', 'proveedores',
            'unidad_medida', 'precio_unitario', 'stock_minimo', 'activo'
        ]
        widgets = {
            'codigo': forms.TextInput(attrs={'placeholder': 'Ej. RES-001'}),
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej. Lomo Fino de Res'}),
            'precio_unitario': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'stock_minimo': forms.NumberInput(attrs={'step': '0.01', 'min': '0.00'}),
        }
        help_texts = {
            'proveedores': 'Mantén presionada la tecla Ctrl para seleccionar varios proveedores.',
        }

    def clean_codigo(self):
        return self.cleaned_data['codigo'].strip().upper()

    def clean_precio_unitario(self):
        precio = self.cleaned_data['precio_unitario']
        if precio <= Decimal('0.00'):
            raise forms.ValidationError('El precio unitario debe ser mayor a $0.00.')
        return precio


class LoteForm(EstiloFormMixin, forms.ModelForm):
    class Meta:
        model = Lote
        fields = [
            'codigo_lote', 'producto', 'camara_fria', 'proveedor',
            'fecha_caducidad', 'cantidad_inicial', 'cantidad_actual'
        ]
        widgets = {
            'codigo_lote': forms.TextInput(attrs={'placeholder': 'Ej. LOT-2026-001'}),
            'fecha_caducidad': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'cantidad_inicial': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'cantidad_actual': forms.NumberInput(attrs={'step': '0.01', 'min': '0.00'}),
        }
        help_texts = {
            'cantidad_actual': 'Si es un lote nuevo, puedes dejarlo vacío y se copiará la cantidad inicial.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['cantidad_actual'].required = False

    def clean_codigo_lote(self):
        return self.cleaned_data['codigo_lote'].strip().upper()

    def clean(self):
        cleaned_data = super().clean()
        fecha_caducidad = cleaned_data.get('fecha_caducidad')
        cantidad_inicial = cleaned_data.get('cantidad_inicial')
        cantidad_actual = cleaned_data.get('cantidad_actual')

        if not self.instance.pk and cantidad_actual is None and cantidad_inicial is not None:
            cleaned_data['cantidad_actual'] = cantidad_inicial
            cantidad_actual = cantidad_inicial

        if fecha_caducidad:
            hoy = timezone.localdate()
            if not self.instance.pk and fecha_caducidad < hoy:
                self.add_error('fecha_caducidad', 'No puedes registrar un lote nuevo ya caducado.')
            elif self.instance.pk and self.instance.fecha_ingreso and fecha_caducidad < self.instance.fecha_ingreso:
                self.add_error(
                    'fecha_caducidad',
                    'La fecha de caducidad no puede ser anterior a la fecha de ingreso del lote.'
                )

        if cantidad_inicial is not None and cantidad_actual is not None:
            if cantidad_actual > cantidad_inicial:
                self.add_error(
                    'cantidad_actual',
                    'La cantidad actual no puede superar a la cantidad inicial del lote.'
                )

        return cleaned_data