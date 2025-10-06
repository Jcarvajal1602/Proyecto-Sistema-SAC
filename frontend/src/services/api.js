import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para manejo de errores global
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response || error);
    return Promise.reject(error);
  }
);

export const clientesAPI = {
  // Obtener tipos de documento
  getTiposDocumento: async () => {
    try {
      const response = await apiClient.get('/tipos-documento/');
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Buscar cliente por número de documento
  buscarCliente: async (numeroDocumento, tipoDocumento = null) => {
    try {
      const params = { numero_documento: numeroDocumento };
      if (tipoDocumento) {
        params.tipo_documento = tipoDocumento;
      }
      const response = await apiClient.get('/clientes/buscar/', { params });
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Exportar información de cliente
  exportarCliente: async (clienteId, formato = 'csv') => {
    try {
      const response = await apiClient.get(`/clientes/${clienteId}/exportar/`, {
        params: { formato },
        responseType: 'blob',
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Obtener reporte de fidelización
  getReporteFidelizacion: async (formato = 'json') => {
    try {
      if (formato === 'json') {
        const response = await apiClient.get('/clientes/reporte-fidelizacion/', {
          params: { formato },
        });
        return response.data;
      } else {
        const response = await apiClient.get('/clientes/reporte-fidelizacion/', {
          params: { formato },
          responseType: 'blob',
        });
        return response.data;
      }
    } catch (error) {
      throw error;
    }
  },

  // Listar todos los clientes (paginado)
  listarClientes: async (page = 1) => {
    try {
      const response = await apiClient.get('/clientes/', {
        params: { page },
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  },
};

export default apiClient;