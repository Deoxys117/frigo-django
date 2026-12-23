from django.contrib import admin
from .models import CamaraFria, Categoria, Lote, Producto, Proveedor

admin.site.register(Categoria)
admin.site.register(Proveedor)
admin.site.register(CamaraFria)
admin.site.register(Producto)
admin.site.register(Lote)