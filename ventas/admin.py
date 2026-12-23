from django.contrib import admin
from .models import Cliente, DetalleVenta, MetodoPago, Promocion, Venta

admin.site.register(Cliente)
admin.site.register(MetodoPago)
admin.site.register(Promocion)
admin.site.register(Venta)
admin.site.register(DetalleVenta)