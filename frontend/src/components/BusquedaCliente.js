import React, { useState, useEffect } from 'react';
import { Form, Button, Card, Spinner } from 'react-bootstrap';
import Swal from 'sweetalert2';
import { clientesAPI } from '../services/api';

const BusquedaCliente = ({ onClienteEncontrado }) => {
  const [tiposDocumento, setTiposDocumento] = useState([]);
  const [formData, setFormData] = useState({
    tipoDocumento: '',
    numeroDocumento: '',
  });
  const [loading, setLoading] = useState(false);
  const [loadingTipos, setLoadingTipos] = useState(true);

  useEffect(() => {
    cargarTiposDocumento();
  }, []);

  const cargarTiposDocumento = async () => {
    try {
      const data = await clientesAPI.getTiposDocumento();
      console.log('Tipos de documento recibidos:', data);

      // Asegurarse que siempre sea un array
      const tiposArray = Array.isArray(data) ? data : data.results || [];
      setTiposDocumento(tiposArray);

      // Inicializar tipoDocumento si hay datos
      if (tiposArray.length > 0) {
        setFormData(prev => ({ ...prev, tipoDocumento: tiposArray[0].codigo }));
      }
    } catch (error) {
      console.error(error);
      Swal.fire({
        icon: 'error',
        title: 'Error',
        text: 'No se pudieron cargar los tipos de documento',
        confirmButtonColor: '#0d6efd',
      });
    } finally {
      setLoadingTipos(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!formData.numeroDocumento.trim()) {
      Swal.fire({
        icon: 'warning',
        title: 'Campo requerido',
        text: 'Por favor ingrese el número de documento',
        confirmButtonColor: '#0d6efd',
      });
      return;
    }

    setLoading(true);

    try {
      const cliente = await clientesAPI.buscarCliente(
        formData.numeroDocumento,
        formData.tipoDocumento
      );

      Swal.fire({
        icon: 'success',
        title: '¡Cliente encontrado!',
        text: `${cliente.nombre_completo}`,
        timer: 2000,
        showConfirmButton: false,
      });

      onClienteEncontrado(cliente);
    } catch (error) {
      if (error.response && error.response.status === 404) {
        Swal.fire({
          icon: 'info',
          title: 'Cliente no encontrado',
          text: 'No existe un cliente con ese número de documento',
          confirmButtonColor: '#0d6efd',
        });
      } else {
        Swal.fire({
          icon: 'error',
          title: 'Error',
          text: 'Ocurrió un error al buscar el cliente',
          confirmButtonColor: '#0d6efd',
        });
      }
      onClienteEncontrado(null);
    } finally {
      setLoading(false);
    }
  };

  const handleLimpiar = () => {
    setFormData({
      tipoDocumento: tiposDocumento.length > 0 ? tiposDocumento[0].codigo : '',
      numeroDocumento: '',
    });
    onClienteEncontrado(null);
  };

  if (loadingTipos) {
    return (
      <Card className="shadow-sm">
        <Card.Body className="text-center py-5">
          <Spinner animation="border" variant="primary" />
          <p className="mt-3 mb-0">Cargando formulario...</p>
        </Card.Body>
      </Card>
    );
  }

  return (
    <Card className="shadow-sm">
      <Card.Header className="bg-primary text-white">
        <h5 className="mb-0">
          <i className="bi bi-search me-2"></i>
          Búsqueda de Cliente
        </h5>
      </Card.Header>
      <Card.Body>
        <Form onSubmit={handleSubmit}>
          <Form.Group className="mb-3">
            <Form.Label>Tipo de Documento</Form.Label>
            <Form.Select
              name="tipoDocumento"
              value={formData.tipoDocumento}
              onChange={handleInputChange}
              disabled={loading}
            >
              {Array.isArray(tiposDocumento) && tiposDocumento.length > 0 ? (
                tiposDocumento.map((tipo) => (
                  <option key={tipo.codigo} value={tipo.codigo}>
                    {tipo.nombre}
                  </option>
                ))
              ) : (
                <option value="">No hay tipos disponibles</option>
              )}
            </Form.Select>
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>Número de Documento</Form.Label>
            <Form.Control
              type="text"
              name="numeroDocumento"
              value={formData.numeroDocumento}
              onChange={handleInputChange}
              placeholder="Ingrese el número de documento"
              disabled={loading}
            />
          </Form.Group>

          <div className="d-grid gap-2 d-md-flex justify-content-md-end">
            <Button
              variant="secondary"
              onClick={handleLimpiar}
              disabled={loading}
            >
              <i className="bi bi-x-circle me-2"></i>
              Limpiar
            </Button>
            <Button
              variant="primary"
              type="submit"
              disabled={loading}
            >
              {loading ? (
                <>
                  <Spinner
                    as="span"
                    animation="border"
                    size="sm"
                    className="me-2"
                  />
                  Buscando...
                </>
              ) : (
                <>
                  <i className="bi bi-search me-2"></i>
                  Buscar
                </>
              )}
            </Button>
          </div>
        </Form>
      </Card.Body>
    </Card>
  );
};

export default BusquedaCliente;
