from django.contrib import admin
from .models import TipoDocumento, Cliente


@admin.register(TipoDocumento)
class TipoDocumentoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'activo', 'fecha_creacion']
    list_filter = ['activo']
    search_fields = ['codigo', 'nombre']
    ordering = ['nombre']


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = [
        'numero_documento', 'nombre_completo', 'tipo_documento',
        'correo', 'telefono', 'ciudad', 'activo', 'fecha_registro'
    ]
    list_filter = ['tipo_documento', 'activo', 'ciudad', 'fecha_registro']
    search_fields = ['numero_documento', 'nombre', 'apellido', 'correo']
    ordering = ['-fecha_registro']
    readonly_fields = ['fecha_registro', 'fecha_actualizacion']
    
    fieldsets = (
        ('Información Personal', {
            'fields': ('tipo_documento', 'numero_documento', 'nombre', 'apellido')
        }),
        ('Contacto', {
            'fields': ('correo', 'telefono', 'direccion', 'ciudad')
        }),
        ('Estado', {
            'fields': ('activo', 'fecha_registro', 'fecha_actualizacion')
        }),
    )