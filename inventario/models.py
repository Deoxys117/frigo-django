from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Proveedor(models.Model):
    nombre = models.CharField(max_length=150)
    ruc = models.CharField(max_length=13, unique=True)
    telefono = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.ruc})"


class CamaraFria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    temperatura_objetivo = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text='Temperatura en grados °C (ej. -18.00 o 4.00)'
    )
    capacidad_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    ubicacion = models.CharField(max_length=150, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Cámara Fría'
        verbose_name_plural = 'Cámaras Frías'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.temperatura_objetivo} °C)"


class Producto(models.Model):
    UNIDADES = (
        ('KG', 'Kilogramo'),
        ('LB', 'Libra'),
        ('UNIDAD', 'Unidad'),
        ('CAJA', 'Caja'),
    )
    codigo = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=150)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos'
    )
    proveedores = models.ManyToManyField(
        Proveedor,
        related_name='productos',
        blank=True
    )
    unidad_medida = models.CharField(max_length=10, choices=UNIDADES, default='KG')
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    stock_minimo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['nombre']

    @property
    def stock_total(self):
        return sum(lote.cantidad_actual for lote in self.lotes.all())

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Lote(models.Model):
    codigo_lote = models.CharField(max_length=50, unique=True)
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='lotes'
    )
    camara_fria = models.ForeignKey(
        CamaraFria,
        on_delete=models.PROTECT,
        related_name='lotes'
    )
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name='lotes'
    )
    fecha_ingreso = models.DateField(auto_now_add=True)
    fecha_caducidad = models.DateField()
    cantidad_inicial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    cantidad_actual = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    class Meta:
        verbose_name = 'Lote'
        verbose_name_plural = 'Lotes'
        ordering = ['fecha_caducidad']

    def __str__(self):
        return f"Lote {self.codigo_lote} - {self.producto.nombre} (Disp: {self.cantidad_actual})"