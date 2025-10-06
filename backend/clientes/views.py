from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import HttpResponse
from django.db.models import Sum, Count, Q
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import pandas as pd
import csv
import io

from .models import TipoDocumento, Cliente
from .serializers import (
    TipoDocumentoSerializer,
    ClienteSerializer,
    ClienteBasicoSerializer,
    ClienteFidelizacionSerializer
)


class TipoDocumentoViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para tipos de documento (solo lectura)"""
    queryset = TipoDocumento.objects.filter(activo=True)
    serializer_class = TipoDocumentoSerializer


class ClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para clientes con búsqueda y exportación"""
    queryset = Cliente.objects.filter(activo=True)
    serializer_class = ClienteSerializer
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ClienteBasicoSerializer
        return ClienteSerializer
    
    @action(detail=False, methods=['get'], url_path='buscar')
    def buscar_cliente(self, request):
        """
        Busca un cliente por número de documento
        Endpoint: /api/clientes/buscar/?numero_documento=123456
        """
        numero_documento = request.query_params.get('numero_documento', None)
        tipo_documento = request.query_params.get('tipo_documento', None)
        
        if not numero_documento:
            return Response(
                {'error': 'El parámetro numero_documento es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Construir filtro
            filtros = Q(numero_documento=numero_documento)
            
            if tipo_documento:
                filtros &= Q(tipo_documento__codigo=tipo_documento)
            
            cliente = Cliente.objects.select_related('tipo_documento').prefetch_related(
                'compras__detalles__producto'
            ).get(filtros)
            
            serializer = ClienteSerializer(cliente)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except Cliente.DoesNotExist:
            return Response(
                {'error': 'Cliente no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': f'Error al buscar cliente: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'], url_path='exportar')
    def exportar_cliente(self, request, pk=None):
        """
        Exporta la información de un cliente
        Endpoint: /api/clientes/{id}/exportar/?formato=csv|excel|txt
        """
        formato = request.query_params.get('formato', 'csv').lower()
        
        try:
            cliente = self.get_object()
            
            if formato == 'csv':
                return self._exportar_csv(cliente)
            elif formato == 'excel':
                return self._exportar_excel(cliente)
            elif formato == 'txt':
                return self._exportar_txt(cliente)
            else:
                return Response(
                    {'error': 'Formato no válido. Use: csv, excel o txt'},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Exception as e:
            return Response(
                {'error': f'Error al exportar: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _exportar_csv(self, cliente):
        """Exporta cliente a formato CSV"""
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="cliente_{cliente.numero_documento}.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Campo', 'Valor'])
        writer.writerow(['Tipo de Documento', cliente.tipo_documento.nombre])
        writer.writerow(['Número de Documento', cliente.numero_documento])
        writer.writerow(['Nombre', cliente.nombre])
        writer.writerow(['Apellido', cliente.apellido])
        writer.writerow(['Correo', cliente.correo])
        writer.writerow(['Teléfono', cliente.telefono])
        writer.writerow(['Dirección', cliente.direccion or 'N/A'])
        writer.writerow(['Ciudad', cliente.ciudad or 'N/A'])
        writer.writerow(['Fecha Registro', cliente.fecha_registro.strftime('%Y-%m-%d %H:%M:%S')])
        
        # Agregar compras
        writer.writerow([])
        writer.writerow(['COMPRAS'])
        writer.writerow(['Número Orden', 'Fecha', 'Estado', 'Monto Total'])
        
        for compra in cliente.compras.all():
            writer.writerow([
                compra.numero_orden,
                compra.fecha_compra.strftime('%Y-%m-%d %H:%M:%S'),
                compra.estado,
                f"${compra.monto_total:,.2f}"
            ])
        
        return response
    
    def _exportar_excel(self, cliente):
        """Exporta cliente a formato Excel"""
        output = io.BytesIO()
        
        # Crear DataFrames
        datos_cliente = {
            'Campo': [
                'Tipo de Documento', 'Número de Documento', 'Nombre',
                'Apellido', 'Correo', 'Teléfono', 'Dirección',
                'Ciudad', 'Fecha Registro'
            ],
            'Valor': [
                cliente.tipo_documento.nombre,
                cliente.numero_documento,
                cliente.nombre,
                cliente.apellido,
                cliente.correo,
                cliente.telefono,
                cliente.direccion or 'N/A',
                cliente.ciudad or 'N/A',
                cliente.fecha_registro.strftime('%Y-%m-%d %H:%M:%S')
            ]
        }
        
        df_cliente = pd.DataFrame(datos_cliente)
        
        # DataFrame de compras
        compras_data = []
        for compra in cliente.compras.all():
            compras_data.append({
                'Número Orden': compra.numero_orden,
                'Fecha': compra.fecha_compra.strftime('%Y-%m-%d %H:%M:%S'),
                'Estado': compra.estado,
                'Monto Total': float(compra.monto_total)
            })
        
        df_compras = pd.DataFrame(compras_data) if compras_data else pd.DataFrame()
        
        # Escribir a Excel
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_cliente.to_excel(writer, sheet_name='Datos Cliente', index=False)
            if not df_compras.empty:
                df_compras.to_excel(writer, sheet_name='Compras', index=False)
        
        output.seek(0)
        
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="cliente_{cliente.numero_documento}.xlsx"'
        
        return response
    
    def _exportar_txt(self, cliente):
        """Exporta cliente a formato TXT"""
        response = HttpResponse(content_type='text/plain; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="cliente_{cliente.numero_documento}.txt"'
        
        contenido = f"""
========================================
INFORMACIÓN DEL CLIENTE
========================================

Tipo de Documento: {cliente.tipo_documento.nombre}
Número de Documento: {cliente.numero_documento}
Nombre: {cliente.nombre}
Apellido: {cliente.apellido}
Correo: {cliente.correo}
Teléfono: {cliente.telefono}
Dirección: {cliente.direccion or 'N/A'}
Ciudad: {cliente.ciudad or 'N/A'}
Fecha Registro: {cliente.fecha_registro.strftime('%Y-%m-%d %H:%M:%S')}

========================================
COMPRAS
========================================
"""
        
        for compra in cliente.compras.all():
            contenido += f"""
Número Orden: {compra.numero_orden}
Fecha: {compra.fecha_compra.strftime('%Y-%m-%d %H:%M:%S')}
Estado: {compra.estado}
Monto Total: ${compra.monto_total:,.2f}
---
"""
        
        response.write(contenido)
        return response
    
    @action(detail=False, methods=['get'], url_path='reporte-fidelizacion')
    def reporte_fidelizacion(self, request):
        """
        Genera reporte de clientes para fidelización
        Clientes con compras superiores a $5.000.000 en el último mes
        Endpoint: /api/clientes/reporte-fidelizacion/?formato=json|excel
        """
        formato = request.query_params.get('formato', 'json').lower()
        
        # Calcular rango de fechas del último mes
        fecha_fin = datetime.now()
        fecha_inicio = fecha_fin - relativedelta(months=1)
        
        # Consultar clientes con sus compras del último mes
        clientes_fidelizacion = []
        
        clientes = Cliente.objects.filter(activo=True).prefetch_related('compras')
        
        for cliente in clientes:
            total_compras = cliente.compras.filter(
                fecha_compra__gte=fecha_inicio,
                fecha_compra__lte=fecha_fin,
                estado='COMPLETADA'
            ).aggregate(
                total=Sum('monto_total'),
                cantidad=Count('id')
            )
            
            total = total_compras['total'] or 0
            cantidad = total_compras['cantidad'] or 0
            
            # Solo incluir clientes con compras > $5.000.000
            if total > 5000000:
                clientes_fidelizacion.append({
                    'tipo_documento': cliente.tipo_documento.codigo,
                    'numero_documento': cliente.numero_documento,
                    'nombre': cliente.nombre,
                    'apellido': cliente.apellido,
                    'correo': cliente.correo,
                    'telefono': cliente.telefono,
                    'total_compras': float(total),
                    'numero_compras': cantidad
                })
        
        if formato == 'json':
            serializer = ClienteFidelizacionSerializer(clientes_fidelizacion, many=True)
            return Response({
                'fecha_inicio': fecha_inicio.strftime('%Y-%m-%d'),
                'fecha_fin': fecha_fin.strftime('%Y-%m-%d'),
                'total_clientes': len(clientes_fidelizacion),
                'clientes': serializer.data
            }, status=status.HTTP_200_OK)
        
        elif formato == 'excel':
            return self._generar_excel_fidelizacion(clientes_fidelizacion, fecha_inicio, fecha_fin)
        
        else:
            return Response(
                {'error': 'Formato no válido. Use: json o excel'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def _generar_excel_fidelizacion(self, clientes, fecha_inicio, fecha_fin):
        """Genera archivo Excel para reporte de fidelización"""
        output = io.BytesIO()
        
        # Crear DataFrame
        df = pd.DataFrame(clientes)
        
        if not df.empty:
            # Renombrar columnas para el reporte
            df.columns = [
                'Tipo Documento', 'Número Documento', 'Nombre',
                'Apellido', 'Correo', 'Teléfono', 
                'Total Compras', 'Número de Compras'
            ]
            
            # Formatear montos
            df['Total Compras'] = df['Total Compras'].apply(lambda x: f"${x:,.2f}")
        
        # Crear Excel con pandas
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Hoja de resumen
            resumen = pd.DataFrame({
                'Concepto': [
                    'Fecha Inicio',
                    'Fecha Fin',
                    'Total Clientes Elegibles',
                    'Monto Mínimo Requerido'
                ],
                'Valor': [
                    fecha_inicio.strftime('%Y-%m-%d'),
                    fecha_fin.strftime('%Y-%m-%d'),
                    len(clientes),
                    '$5.000.000'
                ]
            })
            resumen.to_excel(writer, sheet_name='Resumen', index=False)
            
            # Hoja de clientes
            if not df.empty:
                df.to_excel(writer, sheet_name='Clientes Fidelización', index=False)
        
        output.seek(0)
        
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="reporte_fidelizacion.xlsx"'
        
        return response