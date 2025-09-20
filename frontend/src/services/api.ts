import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 요청 인터셉터
api.interceptors.request.use(
  (config) => {
    // 토큰이 있다면 헤더에 추가
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 응답 인터셉터
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // 인증 실패 시 토큰 제거
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// RAG 검색 API
export const ragAPI = {
  searchDocuments: async (params: {
    query: string;
    category?: string;
    government?: string;
    limit?: number;
  }) => {
    const response = await api.post('/rag/search', params);
    return response.data;
  },

  chatWithDocuments: async (params: { query: string }) => {
    const response = await api.post('/rag/chat', params);
    return response.data;
  },

  uploadDocuments: async (files: File[]) => {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));
    const response = await api.post('/rag/documents/upload', formData);
    return response.data;
  },

  deleteDocument: async (documentId: string) => {
    const response = await api.delete(`/rag/documents/${documentId}`);
    return response.data;
  },
};

// 알림 API
export const notificationAPI = {
  sendNotification: async (params: {
    user_id: string;
    notification_type: string;
    message: string;
  }) => {
    const response = await api.post('/agents/notifications/send', params);
    return response.data;
  },

  scheduleNotifications: async () => {
    const response = await api.get('/agents/notifications/schedule');
    return response.data;
  },
};

// 워크플로우 API
export const workflowAPI = {
  integrateWorkflow: async (params: {
    user_id: string;
    task_type: string;
    description: string;
    priority: string;
  }) => {
    const response = await api.post('/workflows/integrate', params);
    return response.data;
  },

  analyzeDailyReport: async (params: {
    user_id: string;
    report_date: string;
    content: string;
  }) => {
    const response = await api.post('/workflows/daily-report/analyze', params);
    return response.data;
  },

  getWorkflowStatus: async (workflowId: string) => {
    const response = await api.get(`/workflows/status/${workflowId}`);
    return response.data;
  },

  pauseWorkflow: async (workflowId: string) => {
    const response = await api.post(`/workflows/pause/${workflowId}`);
    return response.data;
  },

  resumeWorkflow: async (workflowId: string) => {
    const response = await api.post(`/workflows/resume/${workflowId}`);
    return response.data;
  },

  cancelWorkflow: async (workflowId: string) => {
    const response = await api.delete(`/workflows/cancel/${workflowId}`);
    return response.data;
  },

  getWorkflowHistory: async (userId: string, limit: number = 10) => {
    const response = await api.get(`/workflows/history/${userId}?limit=${limit}`);
    return response.data;
  },
};

// 법령 워크플로우 API
export const lawWorkflowAPI = {
  startWorkflow: async (params: {
    keywords: string[];
    space_key: string;
    max_per_keyword?: number;
  }) => {
    const response = await api.post('/law-workflows/workflow/start', params);
    return response.data;
  },

  executeWorkflow: async (params: {
    keywords: string[];
    space_key: string;
    max_per_keyword?: number;
  }) => {
    const response = await api.post('/law-workflows/workflow/execute', params);
    return response.data;
  },

  getWorkflowStatus: async (workflowId: string) => {
    const response = await api.get(`/law-workflows/workflow/${workflowId}/status`);
    return response.data;
  },

  getAllWorkflows: async () => {
    const response = await api.get('/law-workflows/workflow/list');
    return response.data;
  },

  retryWorkflow: async (workflowId: string) => {
    const response = await api.post(`/law-workflows/workflow/${workflowId}/retry`);
    return response.data;
  },

  getDownloadedFiles: async () => {
    const response = await api.get('/law-workflows/downloaded-files');
    return response.data;
  },

  getUploadHistory: async () => {
    const response = await api.get('/law-workflows/confluence/upload-history');
    return response.data;
  },

  cleanupFiles: async (days: number = 30) => {
    const response = await api.delete(`/law-workflows/cleanup-files?days=${days}`);
    return response.data;
  },

  getConfluenceSpaces: async () => {
    const response = await api.get('/law-workflows/confluence/spaces');
    return response.data;
  },

  getConfluencePages: async (spaceKey: string) => {
    const response = await api.get(`/law-workflows/confluence/pages/${spaceKey}`);
    return response.data;
  },

  createConfluencePage: async (params: {
    space_key: string;
    title: string;
    content: string;
    parent_id?: string;
  }) => {
    const response = await api.post('/law-workflows/confluence/create-page', params);
    return response.data;
  },

  updateConfluencePage: async (pageId: string, params: {
    title?: string;
    content?: string;
  }) => {
    const response = await api.put(`/law-workflows/confluence/update-page/${pageId}`, params);
    return response.data;
  },

  deleteConfluencePage: async (pageId: string) => {
    const response = await api.delete(`/law-workflows/confluence/delete-page/${pageId}`);
    return response.data;
  },
};

export default api;

