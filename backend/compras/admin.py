from django.contrib import admin
from .models import CategoriaProducto, Producto, Compra, DetalleCompra


@admin.register(CategoriaProducto)
class CategoriaProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre']


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'categoria', 'precio', 'activo']
    list_filter = ['categoria', 'activo']
    search_fields = ['codigo', 'nombre']
    ordering = ['nombre']


class DetalleCompraInline(admin.TabularInline):
    model = DetalleCompra
    extra = 1
    readonly_fields = ['subtotal']


@admin.register(Compra)
class CompraAdmin(admin.ModelAdmin):
    list_display = [
        'numero_orden', 'cliente', 'fecha_compra',
        'estado', 'monto_total', 'metodo_pago'
    ]
    list_filter = ['estado', 'fecha_compra', 'metodo_pago']
    search_fields = ['numero_orden', 'cliente__nombre', 'cliente__apellido', 'cliente__numero_documento']
    ordering = ['-fecha_compra']
    readonly_fields = ['fecha_compra', 'fecha_actualizacion', 'monto_total']
    inlines = [DetalleCompraInline]
    
    fieldsets = (
        ('Información General', {
            'fields': ('cliente', 'numero_orden', 'estado', 'metodo_pago')
        }),
        ('Montos', {
            'fields': ('subtotal', 'impuestos', 'descuento', 'monto_total')
        }),
        ('Fechas', {
            'fields': ('fecha_compra', 'fecha_actualizacion')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
    )


@admin.register(DetalleCompra)
class DetalleCompraAdmin(admin.ModelAdmin):
    list_display = ['compra', 'producto', 'cantidad', 'precio_unitario', 'subtotal']
    list_filter = ['compra__fecha_compra']
    search_fields = ['compra__numero_orden', 'producto__nombre']
    readonly_fields = ['subtotal']