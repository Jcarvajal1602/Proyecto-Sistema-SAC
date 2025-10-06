import React, { useState } from 'react';
import { Container, Row, Col, Nav, Tab } from 'react-bootstrap';
import BusquedaCliente from './components/BusquedaCliente';
import InformacionCliente from './components/InformacionCliente';
import ReporteFidelizacion from './components/ReporteFidelizacion';
import 'bootstrap/dist/css/bootstrap.min.css';
import 'bootstrap-icons/font/bootstrap-icons.css';
import './App.css';

function App() {
  const [clienteSeleccionado, setClienteSeleccionado] = useState(null);

  const handleClienteEncontrado = (cliente) => {
    setClienteSeleccionado(cliente);
  };

  return (
    <div className="App">
      {/* Header */}
      <header className="bg-primary text-white py-4 shadow">
        <Container>
          <div className="d-flex align-items-center">
            <i className="bi bi-building display-4 me-3"></i>
            <div>
              <h1 className="mb-0 h2">Sistema SAC - Ríos del Desierto SAS</h1>
              <p className="mb-0 opacity-75">
                Sistema de Atención al Cliente
              </p>
            </div>
          </div>
        </Container>
      </header>

      {/* Main Content */}
      <Container className="my-5">
        <Tab.Container defaultActiveKey="busqueda">
          <Row>
            <Col xs={12} className="mb-4">
              <Nav variant="tabs" className="shadow-sm">
                <Nav.Item>
                  <Nav.Link eventKey="busqueda">
                    <i className="bi bi-search me-2"></i>
                    Búsqueda de Cliente
                  </Nav.Link>
                </Nav.Item>
                <Nav.Item>
                  <Nav.Link eventKey="fidelizacion">
                    <i className="bi bi-trophy me-2"></i>
                    Reporte de Fidelización
                  </Nav.Link>
                </Nav.Item>
              </Nav>
            </Col>
          </Row>

          <Tab.Content>
            {/* Tab de Búsqueda */}
            <Tab.Pane eventKey="busqueda">
              <Row>
                <Col lg={4} className="mb-4">
                  <BusquedaCliente
                    onClienteEncontrado={handleClienteEncontrado}
                  />
                </Col>
                <Col lg={8}>
                  <InformacionCliente cliente={clienteSeleccionado} />
                </Col>
              </Row>
            </Tab.Pane>

            {/* Tab de Fidelización */}
            <Tab.Pane eventKey="fidelizacion">
              <ReporteFidelizacion />
            </Tab.Pane>
          </Tab.Content>
        </Tab.Container>
      </Container>

      {/* Footer */}
      <footer className="bg-dark text-white py-4 mt-5">
        <Container>
          <Row>
            <Col md={6}>
              <h5>Ríos del Desierto SAS</h5>
              <p className="text-muted mb-0">
                Sistema de Atención al Cliente - SAC
              </p>
            </Col>
            <Col md={6} className="text-md-end">
              <p className="text-muted mb-0">
                © 2024 Todos los derechos reservados
              </p>
              <small className="text-muted">
                Desarrollado con Django REST Framework & React
              </small>
            </Col>
          </Row>
        </Container>
      </footer>
    </div>
  );
}

export default App;