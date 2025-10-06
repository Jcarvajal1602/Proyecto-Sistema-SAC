from django.core.management.base import BaseCommand
import random
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone

from clientes.models import TipoDocumento, Cliente
from compras.models import CategoriaProducto, Producto, Compra, DetalleCompra


class Command(BaseCommand):
    help = 'Poblar la base de datos con datos de prueba'

    def handle(self, *args, **kwargs):
        self.stdout.write("\n" + "="*50)
        self.stdout.write("POBLANDO BASE DE DATOS CON DATOS DE PRUEBA")
        self.stdout.write("="*50 + "\n")
        
        self.crear_tipos_documento()
        self.crear_categorias_productos()
        self.crear_productos()
        self.crear_clientes()
        self.crear_compras()
        
        self.stdout.write("\n" + "="*50)
        self.stdout.write(self.style.SUCCESS("✓ BASE DE DATOS POBLADA EXITOSAMENTE"))
        self.stdout.write("="*50 + "\n")
        
        # Mostrar resumen
        self.stdout.write("\nRESUMEN:")
        self.stdout.write(f"- Tipos de documento: {TipoDocumento.objects.count()}")
        self.stdout.write(f"- Clientes: {Cliente.objects.count()}")
        self.stdout.write(f"- Categorías: {CategoriaProducto.objects.count()}")
        self.stdout.write(f"- Productos: {Producto.objects.count()}")
        self.stdout.write(f"- Compras: {Compra.objects.count()}")
        self.stdout.write(f"- Detalles de compra: {DetalleCompra.objects.count()}")
        self.stdout.write("")

    def crear_tipos_documento(self):
        """Crear tipos de documento"""
        tipos = [
            {'codigo': 'CC', 'nombre': 'Cédula de Ciudadanía', 'descripcion': 'Documento de identidad colombiano'},
            {'codigo': 'NIT', 'nombre': 'NIT', 'descripcion': 'Número de Identificación Tributaria'},
            {'codigo': 'CE', 'nombre': 'Cédula de Extranjería', 'descripcion': 'Documento para extranjeros residentes'},
            {'codigo': 'PAS', 'nombre': 'Pasaporte', 'descripcion': 'Documento de viaje internacional'},
        ]
        
        for tipo_data in tipos:
            TipoDocumento.objects.get_or_create(
                codigo=tipo_data['codigo'],
                defaults=tipo_data
            )
        
        self.stdout.write(self.style.SUCCESS("✓ Tipos de documento creados"))

    def crear_categorias_productos(self):
        """Crear categorías de productos"""
        categorias = [
            {'nombre': 'Electrónica', 'descripcion': 'Dispositivos electrónicos y tecnología'},
            {'nombre': 'Ropa', 'descripcion': 'Prendas de vestir'},
            {'nombre': 'Hogar', 'descripcion': 'Artículos para el hogar'},
            {'nombre': 'Deportes', 'descripcion': 'Equipamiento deportivo'},
            {'nombre': 'Libros', 'descripcion': 'Libros y revistas'},
        ]
        
        for cat_data in categorias:
            CategoriaProducto.objects.get_or_create(
                nombre=cat_data['nombre'],
                defaults=cat_data
            )
        
        self.stdout.write(self.style.SUCCESS("✓ Categorías de productos creadas"))

    def crear_productos(self):
        """Crear productos"""
        categorias = CategoriaProducto.objects.all()
        
        productos_data = [
            # Electrónica
            ('ELEC001', 'Laptop HP', 2500000, 'Electrónica'),
            ('ELEC002', 'Mouse Logitech', 45000, 'Electrónica'),
            ('ELEC003', 'Teclado Mecánico', 180000, 'Electrónica'),
            ('ELEC004', 'Monitor Samsung 27"', 850000, 'Electrónica'),
            ('ELEC005', 'Auriculares Sony', 320000, 'Electrónica'),
            # Ropa
            ('ROPA001', 'Camisa Formal', 120000, 'Ropa'),
            ('ROPA002', 'Pantalón Jean', 150000, 'Ropa'),
            ('ROPA003', 'Zapatos Deportivos', 280000, 'Ropa'),
            ('ROPA004', 'Chaqueta', 350000, 'Ropa'),
            # Hogar
            ('HOGAR001', 'Licuadora', 180000, 'Hogar'),
            ('HOGAR002', 'Cafetera', 250000, 'Hogar'),
            ('HOGAR003', 'Juego de Ollas', 420000, 'Hogar'),
            ('HOGAR004', 'Aspiradora', 580000, 'Hogar'),
            # Deportes
            ('DEP001', 'Balón Fútbol', 85000, 'Deportes'),
            ('DEP002', 'Raqueta Tenis', 320000, 'Deportes'),
            ('DEP003', 'Pesas 10kg', 150000, 'Deportes'),
            # Libros
            ('LIB001', 'Libro Python Avanzado', 120000, 'Libros'),
            ('LIB002', 'Novela Bestseller', 65000, 'Libros'),
        ]
        
        for codigo, nombre, precio, cat_nombre in productos_data:
            categoria = categorias.get(nombre=cat_nombre)
            Producto.objects.get_or_create(
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'precio': Decimal(str(precio)),
                    'categoria': categoria,
                    'descripcion': f'Descripción de {nombre}'
                }
            )
        
        self.stdout.write(self.style.SUCCESS("✓ Productos creados"))

    def crear_clientes(self):
        """Crear clientes de prueba"""
        tipo_cc = TipoDocumento.objects.get(codigo='CC')
        tipo_nit = TipoDocumento.objects.get(codigo='NIT')
        tipo_ce = TipoDocumento.objects.get(codigo='CE')
        tipo_pas = TipoDocumento.objects.get(codigo='PAS')
        
        clientes_data = [
            {
                'tipo_documento': tipo_cc,
                'numero_documento': '1234567890',
                'nombre': 'Juan',
                'apellido': 'Pérez',
                'correo': 'juan.perez@email.com',
                'telefono': '3001234567',
                'direccion': 'Calle 123 #45-67',
                'ciudad': 'Bogotá'
            },
            {
                'tipo_documento': tipo_cc,
                'numero_documento': '9876543210',
                'nombre': 'María',
                'apellido': 'González',
                'correo': 'maria.gonzalez@email.com',
                'telefono': '3109876543',
                'direccion': 'Carrera 80 #12-34',
                'ciudad': 'Medellín'
            },
            {
                'tipo_documento': tipo_nit,
                'numero_documento': '900123456-7',
                'nombre': 'Empresa',
                'apellido': 'Tech Solutions SAS',
                'correo': 'contacto@techsolutions.com',
                'telefono': '6012345678',
                'direccion': 'Av. Eldorado #100-20',
                'ciudad': 'Bogotá'
            },
            {
                'tipo_documento': tipo_cc,
                'numero_documento': '1122334455',
                'nombre': 'Carlos',
                'apellido': 'Rodríguez',
                'correo': 'carlos.rodriguez@email.com',
                'telefono': '3201122334',
                'direccion': 'Calle 50 #30-40',
                'ciudad': 'Cali'
            },
            {
                'tipo_documento': tipo_ce,
                'numero_documento': 'CE-998877',
                'nombre': 'Ana',
                'apellido': 'Martínez',
                'correo': 'ana.martinez@email.com',
                'telefono': '3159988776',
                'direccion': 'Carrera 15 #90-80',
                'ciudad': 'Barranquilla'
            },
            {
                'tipo_documento': tipo_pas,
                'numero_documento': 'PAS-AB123456',
                'nombre': 'Roberto',
                'apellido': 'Silva',
                'correo': 'roberto.silva@email.com',
                'telefono': '3187654321',
                'direccion': 'Calle 70 #25-15',
                'ciudad': 'Cartagena'
            },
        ]
        
        for cliente_data in clientes_data:
            Cliente.objects.get_or_create(
                numero_documento=cliente_data['numero_documento'],
                defaults=cliente_data
            )
        
        self.stdout.write(self.style.SUCCESS("✓ Clientes creados"))

    def crear_compras(self):
        """Crear compras de prueba con montos variados"""
        clientes = Cliente.objects.all()
        productos = list(Producto.objects.all())
        
        # Crear compras del último mes
        fecha_actual = timezone.now()
        
        contador_orden = 1000
        
        for cliente in clientes:
            # Determinar cantidad de compras por cliente (algunos superarán los 5M)
            if cliente.numero_documento in ['1234567890', '9876543210', '900123456-7']:
                # Estos clientes tendrán compras que superen 5M
                num_compras = random.randint(3, 6)
            else:
                num_compras = random.randint(1, 3)
            
            for _ in range(num_compras):
                # Fecha aleatoria en el último mes
                dias_atras = random.randint(0, 30)
                fecha_compra = fecha_actual - timedelta(days=dias_atras)
                
                # Crear compra
                numero_orden = f"ORD-{contador_orden}"
                contador_orden += 1
                
                # Calcular subtotal basado en productos aleatorios
                num_productos = random.randint(1, 5)
                productos_compra = random.sample(productos, num_productos)
                
                subtotal = Decimal('0')
                
                compra = Compra.objects.create(
                    cliente=cliente,
                    numero_orden=numero_orden,
                    fecha_compra=fecha_compra,
                    estado='COMPLETADA',
                    subtotal=Decimal('0'),  # Se calculará después
                    impuestos=Decimal('0'),
                    descuento=Decimal('0'),
                    metodo_pago=random.choice(['Tarjeta Crédito', 'Tarjeta Débito', 'PSE', 'Efectivo']),
                    notas=f'Compra realizada el {fecha_compra.strftime("%Y-%m-%d")}'
                )
                
                # Crear detalles de compra
                for producto in productos_compra:
                    cantidad = random.randint(1, 3)
                    
                    # Para clientes VIP, ocasionalmente aumentar cantidad para superar 5M
                    if cliente.numero_documento in ['1234567890', '9876543210', '900123456-7']:
                        if producto.precio > 1000000:
                            cantidad = random.randint(2, 4)
                    
                    precio_unitario = producto.precio
                    subtotal_detalle = precio_unitario * cantidad
                    
                    DetalleCompra.objects.create(
                        compra=compra,
                        producto=producto,
                        cantidad=cantidad,
                        precio_unitario=precio_unitario,
                        subtotal=subtotal_detalle
                    )
                    
                    subtotal += subtotal_detalle
                
                # Actualizar compra con totales
                impuestos = subtotal * Decimal('0.19')  # IVA 19%
                compra.subtotal = subtotal
                compra.impuestos = impuestos
                compra.monto_total = subtotal + impuestos
                compra.save()
        
        self.stdout.write(self.style.SUCCESS("✓ Compras creadas"))