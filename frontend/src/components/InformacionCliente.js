import React, { useState } from 'react';
import { Card, Table, Badge, Button, Dropdown, Spinner, Accordion } from 'react-bootstrap';
import Swal from 'sweetalert2';
import { clientesAPI } from '../services/api';

const InformacionCliente = ({ cliente }) => {
  const [exportando, setExportando] = useState(false);

  if (!cliente) {
    return (
      <Card className="shadow-sm">
        <Card.Body className="text-center py-5 text-muted">
          <i className="bi bi-person-x" style={{ fontSize: '3rem' }}></i>
          <p className="mt-3 mb-0">
            No hay información de cliente para mostrar
          </p>
          <small>Use el formulario de búsqueda para encontrar un cliente</small>
        </Card.Body>
      </Card>
    );
  }

  const descargarArchivo = (blob, nombreArchivo) => {
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = nombreArchivo;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  };

  const handleExportar = async (formato) => {
    setExportando(true);

    try {
      const blob = await clientesAPI.exportarCliente(cliente.id, formato);
      
      const extensiones = {
        csv: 'csv',
        excel: 'xlsx',
        txt: 'txt',
      };
      
      const nombreArchivo = `cliente_${cliente.numero_documento}.${extensiones[formato]}`;
      descargarArchivo(blob, nombreArchivo);

      Swal.fire({
        icon: 'success',
        title: '¡Exportado!',
        text: `Archivo ${formato.toUpperCase()} descargado correctamente`,
        timer: 2000,
        showConfirmButton: false,
      });
    } catch (error) {
      Swal.fire({
        icon: 'error',
        title: 'Error',
        text: 'No se pudo exportar la información',
        confirmButtonColor: '#0d6efd',
      });
    } finally {
      setExportando(false);
    }
  };

  const formatearFecha = (fecha) => {
    return new Date(fecha).toLocaleString('es-CO', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const formatearMoneda = (valor) => {
    return new Intl.NumberFormat('es-CO', {
      style: 'currency',
      currency: 'COP',
      minimumFractionDigits: 0,
    }).format(valor);
  };

  const getEstadoBadge = (estado) => {
    const estados = {
      COMPLETADA: 'success',
      PENDIENTE: 'warning',
      PROCESANDO: 'info',
      CANCELADA: 'danger',
      REEMBOLSADA: 'secondary',
    };
    return estados[estado] || 'secondary';
  };

  return (
    <div>
      {/* Información Personal */}
      <Card className="shadow-sm mb-4">
        <Card.Header className="bg-success text-white d-flex justify-content-between align-items-center">
          <h5 className="mb-0">
            <i className="bi bi-person-circle me-2"></i>
            Información del Cliente
          </h5>
          <Dropdown>
            <Dropdown.Toggle
              variant="light"
              size="sm"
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
                  <i className="bi bi-download me-2"></i>
                  Exportar
                </>
              )}
            </Dropdown.Toggle>

            <Dropdown.Menu>
              <Dropdown.Item onClick={() => handleExportar('csv')}>
                <i className="bi bi-filetype-csv me-2"></i>
                Exportar CSV
              </Dropdown.Item>
              <Dropdown.Item onClick={() => handleExportar('excel')}>
                <i className="bi bi-file-earmark-excel me-2"></i>
                Exportar Excel
              </Dropdown.Item>
              <Dropdown.Item onClick={() => handleExportar('txt')}>
                <i className="bi bi-file-earmark-text me-2"></i>
                Exportar TXT
              </Dropdown.Item>
            </Dropdown.Menu>
          </Dropdown>
        </Card.Header>
        <Card.Body>
          <Table responsive hover className="mb-0">
            <tbody>
              <tr>
                <th width="30%">Tipo de Documento:</th>
                <td>{cliente.tipo_documento_nombre}</td>
              </tr>
              <tr>
                <th>Número de Documento:</th>
                <td>
                  <strong>{cliente.numero_documento}</strong>
                </td>
              </tr>
              <tr>
                <th>Nombre Completo:</th>
                <td>{cliente.nombre_completo}</td>
              </tr>
              <tr>
                <th>Correo Electrónico:</th>
                <td>
                  <a href={`mailto:${cliente.correo}`}>{cliente.correo}</a>
                </td>
              </tr>
              <tr>
                <th>Teléfono:</th>
                <td>
                  <a href={`tel:${cliente.telefono}`}>{cliente.telefono}</a>
                </td>
              </tr>
              {cliente.direccion && (
                <tr>
                  <th>Dirección:</th>
                  <td>{cliente.direccion}</td>
                </tr>
              )}
              {cliente.ciudad && (
                <tr>
                  <th>Ciudad:</th>
                  <td>{cliente.ciudad}</td>
                </tr>
              )}
              <tr>
                <th>Fecha de Registro:</th>
                <td>{formatearFecha(cliente.fecha_registro)}</td>
              </tr>
            </tbody>
          </Table>
        </Card.Body>
      </Card>

      {/* Resumen de Compras */}
      <Card className="shadow-sm mb-4">
        <Card.Header className="bg-info text-white">
          <h5 className="mb-0">
            <i className="bi bi-cart-check me-2"></i>
            Resumen de Compras
          </h5>
        </Card.Header>
        <Card.Body>
          <div className="row text-center">
            <div className="col-md-6 mb-3 mb-md-0">
              <div className="p-3 bg-light rounded">
                <h6 className="text-muted mb-2">Total de Compras</h6>
                <h3 className="mb-0 text-primary">
                  {formatearMoneda(cliente.total_compras)}
                </h3>
              </div>
            </div>
            <div className="col-md-6">
              <div className="p-3 bg-light rounded">
                <h6 className="text-muted mb-2">Número de Compras</h6>
                <h3 className="mb-0 text-success">
                  {cliente.numero_compras}
                </h3>
              </div>
            </div>
          </div>
        </Card.Body>
      </Card>

      {/* Historial de Compras */}
      <Card className="shadow-sm">
        <Card.Header className="bg-warning text-dark">
          <h5 className="mb-0">
            <i className="bi bi-clock-history me-2"></i>
            Historial de Compras
          </h5>
        </Card.Header>
        <Card.Body>
          {cliente.compras && cliente.compras.length > 0 ? (
            <Accordion defaultActiveKey="0">
              {cliente.compras.map((compra, index) => (
                <Accordion.Item eventKey={index.toString()} key={compra.id}>
                  <Accordion.Header>
                    <div className="d-flex justify-content-between w-100 me-3">
                      <span>
                        <strong>{compra.numero_orden}</strong> - {formatearFecha(compra.fecha_compra)}
                      </span>
                      <span>
                        <Badge bg={getEstadoBadge(compra.estado)} className="me-2">
                          {compra.estado}
                        </Badge>
                        <strong>{formatearMoneda(compra.monto_total)}</strong>
                      </span>
                    </div>
                  </Accordion.Header>
                  <Accordion.Body>
                    <Table responsive size="sm" className="mb-3">
                      <tbody>
                        <tr>
                          <th width="30%">Subtotal:</th>
                          <td>{formatearMoneda(compra.subtotal)}</td>
                        </tr>
                        <tr>
                          <th>Impuestos:</th>
                          <td>{formatearMoneda(compra.impuestos)}</td>
                        </tr>
                        <tr>
                          <th>Descuento:</th>
                          <td>{formatearMoneda(compra.descuento)}</td>
                        </tr>
                        <tr>
                          <th>Total:</th>
                          <td>
                            <strong>{formatearMoneda(compra.monto_total)}</strong>
                          </td>
                        </tr>
                        {compra.metodo_pago && (
                          <tr>
                            <th>Método de Pago:</th>
                            <td>{compra.metodo_pago}</td>
                          </tr>
                        )}
                      </tbody>
                    </Table>

                    {compra.detalles && compra.detalles.length > 0 && (
                      <>
                        <h6 className="mt-3 mb-2">Productos:</h6>
                        <Table responsive size="sm" striped bordered hover>
                          <thead className="table-light">
                            <tr>
                              <th>Código</th>
                              <th>Producto</th>
                              <th className="text-center">Cantidad</th>
                              <th className="text-end">Precio Unit.</th>
                              <th className="text-end">Subtotal</th>
                            </tr>
                          </thead>
                          <tbody>
                            {compra.detalles.map((detalle) => (
                              <tr key={detalle.id}>
                                <td>{detalle.producto_codigo}</td>
                                <td>{detalle.producto_nombre}</td>
                                <td className="text-center">{detalle.cantidad}</td>
                                <td className="text-end">
                                  {formatearMoneda(detalle.precio_unitario)}
                                </td>
                                <td className="text-end">
                                  {formatearMoneda(detalle.subtotal)}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </Table>
                      </>
                    )}

                    {compra.notas && (
                      <div className="mt-3">
                        <h6>Notas:</h6>
                        <p className="text-muted mb-0">{compra.notas}</p>
                      </div>
                    )}
                  </Accordion.Body>
                </Accordion.Item>
              ))}
            </Accordion>
          ) : (
            <div className="text-center py-4 text-muted">
              <i className="bi bi-cart-x" style={{ fontSize: '2rem' }}></i>
              <p className="mt-2 mb-0">No hay compras registradas</p>
            </div>
          )}
        </Card.Body>
      </Card>
    </div>
  );
};

export default InformacionCliente;