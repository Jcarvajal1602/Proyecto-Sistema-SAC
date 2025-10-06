from django.db import models
from django.core.validators import RegexValidator


class TipoDocumento(models.Model):
    """Modelo para tipos de documento"""
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tipos_documento'
        verbose_name = 'Tipo de Documento'
        verbose_name_plural = 'Tipos de Documento'
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Cliente(models.Model):
    """Modelo para clientes"""
    tipo_documento = models.ForeignKey(
        TipoDocumento,
        on_delete=models.PROTECT,
        related_name='clientes'
    )
    numero_documento = models.CharField(
        max_length=20,
        unique=True,
        validators=[
            RegexValidator(
                regex='^[0-9A-Za-z-]+$',
                message='El número de documento solo puede contener letras, números y guiones'
            )
        ]
    )
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    telefono = models.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex='^\+?1?\d{9,15}$',
                message='El teléfono debe tener entre 9 y 15 dígitos'
            )
        ]
    )
    direccion = models.CharField(max_length=255, blank=True, null=True)
    ciudad = models.CharField(max_length=100, blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'clientes'
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['-fecha_registro']
        indexes = [
            models.Index(fields=['numero_documento']),
            models.Index(fields=['correo']),
        ]
    
    def __str__(self):
        return f"{self.nombre} {self.apellido} - {self.numero_documento}"
    
    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"
    
    def total_compras_mes(self, fecha_inicio, fecha_fin):
        """Calcula el total de compras en un rango de fechas"""
        from django.db.models import Sum
        total = self.compras.filter(
            fecha_compra__gte=fecha_inicio,
            fecha_compra__lte=fecha_fin,
            estado='COMPLETADA'
        ).aggregate(total=Sum('monto_total'))
        return total['total'] or 0