import React, { useState } from 'react';
import { Card, Button, Table, Badge, Spinner, Alert } from 'react-bootstrap';
import Swal from 'sweetalert2';
import { clientesAPI } from '../services/api';

const ReporteFidelizacion = () => {
  const [datos, setDatos] = useState(null);
  const [loading, setLoading] = useState(false);
  const [exportando, setExportando] = useState(false);

  const cargarReporte = async () => {
    setLoading(true);

    try {
      const response = await clientesAPI.getReporteFidelizacion('json');
      setDatos(response);

      if (response.total_clientes === 0) {
        Swal.fire({
          icon: 'info',
          title: 'Sin resultados',
          text: 'No hay clientes que superen el monto de $5.000.000 en el último mes',
          confirmButtonColor: '#0d6efd',
        });
      }
    } catch (error) {
      Swal.fire({
        icon: 'error',
        title: 'Error',
        text: 'No se pudo cargar el reporte de fidelización',
        confirmButtonColor: '#0d6efd',
      });
      setDatos(null);
    } finally {
      setLoading(false);
    }
  };

  const exportarExcel = async () => {
    setExportando(true);

    try {
      const blob = await clientesAPI.getReporteFidelizacion('excel');
      
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'reporte_fidelizacion.xlsx';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      Swal.fire({
        icon: 'success',
        title: '¡Exportado!',
        text: 'Reporte Excel descargado correctamente',
        timer: 2000,
        showConfirmButton: false,
      });
    } catch (error) {
      Swal.fire({
        icon: 'error',
        title: 'Error',
        text: 'No se pudo exportar el reporte',
        confirmButtonColor: '#0d6efd',
      });
    } finally {
      setExportando(false);
    }
  };

  const formatearMoneda = (valor) => {
    return new Intl.NumberFormat('es-CO', {
      style: 'currency',
      currency: 'COP',
      minimumFractionDigits: 0,
    }).format(valor);
  };

  const formatearFecha = (fecha) => {
    return new Date(fecha).toLocaleDateString('es-CO', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  return (
    <Card className="shadow-sm">
      <Card.Header className="bg-primary text-white">
        <div className="d-flex justify-content-between align-items-center">
          <h5 className="mb-0">
            <i className="bi bi-trophy me-2"></i>
            Reporte de Fidelización
          </h5>
          <div>
            <Button
              variant="light"
              size="sm"
              onClick={cargarReporte}
              disabled={loading}
              className="me-2"
            >
              {loading ? (
                <>
                  <Spinner
                    as="span"
                    animation="border"
                    size="sm"
                    className="me-2"
                  />
                  Cargando...
                </>
              ) : (
                <>
                  <i className="bi bi-arrow-clockwise me-2"></i>
                  Generar Reporte
                </>
              )}
            </Button>
            {datos && datos.total_clientes > 0 && (
              <Button
                variant="success"
                size="sm"
                onClick={exportarExcel}
                disabled={exportando}
              >
                {exportando ? (
                  <>
                    <Spinner
                      as="span"
                      animation="border"
                      size="sm"
                      className="me-2"
                    />
                    Exportando...
                  </>
                ) : (
                  <>
                    <i className="bi bi-file-earmark-excel me-2"></i>
                    Exportar Excel
                  </>
                )}
              </Button>
            )}
          </div>
        </div>
      </Card.Header>
      <Card.Body>
        {!datos && !loading && (
          <div className="text-center py-5 text-muted">
            <i className="bi bi-bar-chart" style={{ fontSize: '3rem' }}></i>
            <p className="mt-3 mb-0">
              Haga clic en "Generar Reporte" para ver los clientes elegibles
            </p>
            <small>
              Se mostrarán clientes con compras superiores a $5.000.000 en el último mes
            </small>
          </div>
        )}

        {datos && (
          <>
            <Alert variant="info" className="mb-4">
              <div className="row">
                <div className="col-md-3">
                  <strong>Fecha Inicio:</strong>
                  <br />
                  {formatearFecha(datos.fecha_inicio)}
                </div>
                <div className="col-md-3">
                  <strong>Fecha Fin:</strong>
                  <br />
                  {formatearFecha(datos.fecha_fin)}
                </div>
                <div className="col-md-3">
                  <strong>Clientes Elegibles:</strong>
                  <br />
                  <Badge bg="success" className="fs-6">
                    {datos.total_clientes}
                  </Badge>
                </div>
                <div className="col-md-3">
                  <strong>Monto Mínimo:</strong>
                  <br />
                  {formatearMoneda(5000000)}
                </div>
              </div>
            </Alert>

            {datos.clientes && datos.clientes.length > 0 ? (
              <div className="table-responsive">
                <Table striped bordered hover>
                  <thead className="table-dark">
                    <tr>
                      <th>#</th>
                      <th>Tipo Doc.</th>
                      <th>Número Documento</th>
                      <th>Nombre</th>
                      <th>Apellido</th>
                      <th>Correo</th>
                      <th>Teléfono</th>
                      <th className="text-end">Total Compras</th>
                      <th className="text-center">Nº Compras</th>
                    </tr>
                  </thead>
                  <tbody>
                    {datos.clientes.map((cliente, index) => (
                      <tr key={index}>
                        <td>{index + 1}</td>
                        <td>
                          <Badge bg="secondary">{cliente.tipo_documento}</Badge>
                        </td>
                        <td>{cliente.numero_documento}</td>
                        <td>{cliente.nombre}</td>
                        <td>{cliente.apellido}</td>
                        <td>
                          <small>{cliente.correo}</small>
                        </td>
                        <td>{cliente.telefono}</td>
                        <td className="text-end">
                          <strong className="text-success">
                            {formatearMoneda(cliente.total_compras)}
                          </strong>
                        </td>
                        <td className="text-center">
                          <Badge bg="info">{cliente.numero_compras}</Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </Table>
              </div>
            ) : (
              <Alert variant="warning" className="text-center">
                <i className="bi bi-exclamation-triangle me-2"></i>
                No hay clientes que cumplan con el criterio de fidelización
              </Alert>
            )}
          </>
        )}
      </Card.Body>
    </Card>
  );
};

export default ReporteFidelizacion;