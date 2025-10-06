from rest_framework import serializers
from .models import TipoDocumento, Cliente
from compras.models import Compra, DetalleCompra


class TipoDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoDocumento
        fields = ['id', 'codigo', 'nombre', 'descripcion', 'activo']


class DetalleCompraSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    producto_codigo = serializers.CharField(source='producto.codigo', read_only=True)
    
    class Meta:
        model = DetalleCompra
        fields = [
            'id', 'producto_nombre', 'producto_codigo',
            'cantidad', 'precio_unitario', 'subtotal'
        ]


class CompraSerializer(serializers.ModelSerializer):
    detalles = DetalleCompraSerializer(many=True, read_only=True)
    
    class Meta:
        model = Compra
        fields = [
            'id', 'numero_orden', 'fecha_compra', 'estado',
            'subtotal', 'impuestos', 'descuento', 'monto_total',
            'metodo_pago', 'notas', 'detalles'
        ]


class ClienteSerializer(serializers.ModelSerializer):
    tipo_documento_nombre = serializers.CharField(source='tipo_documento.nombre', read_only=True)
    tipo_documento_codigo = serializers.CharField(source='tipo_documento.codigo', read_only=True)
    nombre_completo = serializers.CharField(read_only=True)
    compras = CompraSerializer(many=True, read_only=True)
    total_compras = serializers.SerializerMethodField()
    numero_compras = serializers.SerializerMethodField()
    
    class Meta:
        model = Cliente
        fields = [
            'id', 'tipo_documento', 'tipo_documento_nombre', 'tipo_documento_codigo',
            'numero_documento', 'nombre', 'apellido', 'nombre_completo',
            'correo', 'telefono', 'direccion', 'ciudad',
            'fecha_registro', 'activo', 'compras',
            'total_compras', 'numero_compras'
        ]
    
    def get_total_compras(self, obj):
        return sum(compra.monto_total for compra in obj.compras.filter(estado='COMPLETADA'))
    
    def get_numero_compras(self, obj):
        return obj.compras.filter(estado='COMPLETADA').count()


class ClienteBasicoSerializer(serializers.ModelSerializer):
    """Serializer básico sin compras para listados"""
    tipo_documento_nombre = serializers.CharField(source='tipo_documento.nombre', read_only=True)
    tipo_documento_codigo = serializers.CharField(source='tipo_documento.codigo', read_only=True)
    nombre_completo = serializers.CharField(read_only=True)
    
    class Meta:
        model = Cliente
        fields = [
            'id', 'tipo_documento_codigo', 'tipo_documento_nombre',
            'numero_documento', 'nombre', 'apellido', 'nombre_completo',
            'correo', 'telefono', 'direccion', 'ciudad',
            'fecha_registro', 'activo'
        ]


class ClienteFidelizacionSerializer(serializers.Serializer):
    """Serializer para reporte de fidelización"""
    tipo_documento = serializers.CharField()
    numero_documento = serializers.CharField()
    nombre = serializers.CharField()
    apellido = serializers.CharField()
    correo = serializers.EmailField()
    telefono = serializers.CharField()
    total_compras = serializers.DecimalField(max_digits=12, decimal_places=2)
    numero_compras = serializers.IntegerField()