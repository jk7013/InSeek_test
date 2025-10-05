/**
 * API 서비스 - 백엔드와의 통신을 담당
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001';

export interface SearchRequest {
  query: string;
  category?: string;
  government?: string;
  limit?: number;
}

export interface SearchResponse {
  query: string;
  results: DocumentResult[];
  total_count: number;
  search_time: number;
}

export interface DocumentResult {
  title: string;
  content: string;
  government: string;
  category: string;
  score: number;
  url: string;
  date: string;
}

export interface ChatRequest {
  query: string;
  category?: string;
  government?: string;
}

export interface ChatResponse {
  answer: string;
  sources: string[];
  confidence: number;
  averageAccuracy?: number;
}

export interface CategoryResponse {
  categories: string[];
}

export interface GovernmentResponse {
  governments: string[];
}

class ApiService {
  private baseUrl: string;

  constructor() {
    this.baseUrl = API_BASE_URL;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    
    const defaultOptions: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    };

    const response = await fetch(url, { ...defaultOptions, ...options });

    if (!response.ok) {
      throw new Error(`API 요청 실패: ${response.status} ${response.statusText}`);
    }

    return response.json();
  }

  /**
   * 문서 검색
   */
  async searchDocuments(request: SearchRequest): Promise<SearchResponse> {
    return this.request<SearchResponse>('/api/rag/search', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  /**
   * 챗봇 대화
   */
  async chatWithDocuments(request: ChatRequest): Promise<ChatResponse> {
    return this.request<ChatResponse>('/api/rag/chat', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  /**
   * 카테고리 목록 조회
   */
  async getCategories(): Promise<CategoryResponse> {
    return this.request<CategoryResponse>('/api/rag/categories');
  }

  /**
   * 지자체 목록 조회
   */
  async getGovernments(): Promise<GovernmentResponse> {
    return this.request<GovernmentResponse>('/api/rag/governments');
  }

  /**
   * 헬스 체크
   */
  async healthCheck(): Promise<{ status: string; timestamp: string }> {
    return this.request<{ status: string; timestamp: string }>('/health');
  }
}

export const apiService = new ApiService();
