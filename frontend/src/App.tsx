import React, { useState, useEffect } from 'react';
import { SearchInterface } from './components/SearchInterface';
import { AnswerDisplay } from './components/AnswerDisplay';
import { Header } from './components/Header';
import { RecentQueries } from './components/RecentQueries';
import MarkdownViewer from './components/MarkdownViewer';
import { apiService, ChatResponse } from './services/api';

interface SearchResult {
  id: string;
  question: string;
  answer: string;
  sources: {
    id: string;
    title: string;
    content: string;
    article: string;
    confidence: number;
  }[];
  timestamp: Date;
  averageAccuracy?: number;
}

// Mock data for demonstration
const mockSearchResults: SearchResult[] = [
  {
    id: '1',
    question: '민원인이 초본 신청하는데 이름이랑 주소는 적혀있는데 주민등록번호가 없는경우에도 교부 가능한가?',
    answer: '네, 교부 가능합니다. 주민등록법 시행령 제47조 제2항에 따르면, 주민등록표등본·초본의 교부신청서에는 신청인의 성명, 주소, 생년월일 등이 기재되어야 하며, 주민등록번호가 누락되었더라도 신청인의 신원을 확인할 수 있는 다른 정보(성명, 주소)가 충분히 기재되어 있다면 교부가 가능합니다. 다만, 신청인의 신원 확인을 위해 추가 확인 절차가 필요할 수 있습니다.',
    sources: [
      {
        id: 'src1',
        title: '주민등록법 시행령',
        content: '제47조(주민등록표등본·초본의 교부신청 등) ② 주민등록표등본·초본의 교부를 신청하는 자는 신청서에 다음 각 호의 사항을 적어야 한다. 1. 신청인의 성명·주소·생년월일 및 신청인과의 관계 2. 교부받을 등본·초본에 기재될 자의 성명·주소·생년월일 3. 교부용도 4. 그 밖에 행정안전부령으로 정하는 사항',
        article: '제47조 제2항',
        confidence: 0.95
      },
      {
        id: 'src2',
        title: '주민등록법 시행규칙',
        content: '제25조(주민등록표등본·초본의 교부신청서 기재사항) 법 시행령 제47조제2항제4호에서 "그 밖에 행정안전부령으로 정하는 사항"이란 다음 각 호의 사항을 말한다. 1. 신청인의 연락처 2. 신청인이 법정대리인인 경우에는 그 자격을 증명할 수 있는 서류의 명칭',
        article: '제25조',
        confidence: 0.88
      }
    ],
    timestamp: new Date('2025-01-15T14:30:00')
  }
];

export default function App() {
  const [currentResult, setCurrentResult] = useState<SearchResult | null>(null);
  const [searchHistory, setSearchHistory] = useState<SearchResult[]>(mockSearchResults);
  const [isLoading, setIsLoading] = useState(false);

  const handleSearch = async (question: string) => {
    setIsLoading(true);
    
    try {
      // 실제 API 호출
      const response: ChatResponse = await apiService.chatWithDocuments({
        query: question
      });
      
      const newResult: SearchResult = {
        id: Date.now().toString(),
        question,
        answer: response.answer,
        sources: response.sources.map((source, index) => ({
          id: `src${index + 1}`,
          title: source,
          content: source,
          article: '',
          confidence: response.confidence,
          accuracy: response.averageAccuracy
        })),
        timestamp: new Date(),
        averageAccuracy: response.averageAccuracy
      };
      
      setCurrentResult(newResult);
      setSearchHistory(prev => [newResult, ...prev.slice(0, 4)]);
    } catch (error) {
      console.error('검색 실패:', error);
      
      // 에러 발생 시 기본 응답
      const errorResult: SearchResult = {
        id: Date.now().toString(),
        question,
        answer: '죄송합니다. 현재 서버에 연결할 수 없습니다. 잠시 후 다시 시도해주세요.',
        sources: [],
        timestamp: new Date()
      };
      
      setCurrentResult(errorResult);
      setSearchHistory(prev => [errorResult, ...prev.slice(0, 4)]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectFromHistory = (result: SearchResult) => {
    setCurrentResult(result);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      <Header />
      
      {!currentResult && !isLoading ? (
        // Landing page with centered search - optimized for single screen
        <div className="flex flex-col items-center justify-center h-[calc(100vh-85px)] px-4 py-4">
          <div className="w-full max-w-4xl mx-auto space-y-5">
            <div className="text-center space-y-3">
              <div className="inline-block px-3 py-1 bg-gradient-to-r from-yellow-500 via-green-500 to-blue-600 text-white text-xs rounded-full">
                ONLY FOR STAR ⭐
              </div>
              <h1 className="text-3xl lg:text-4xl tracking-tight bg-gradient-to-r from-blue-600 via-blue-700 to-blue-800 bg-clip-text text-transparent">
                자치법규에 대해 무엇이든 물어보세요
              </h1>
              <p className="text-lg text-slate-600">
                AI가 60,000건의 자치법규에서 정확한 답변을 찾아드립니다
              </p>
            </div>
            
            <div className="max-w-2xl mx-auto">
              <SearchInterface onSearch={handleSearch} isLoading={isLoading} variant="large" />
            </div>
            
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 max-w-4xl mx-auto">
              <div className="group p-4 rounded-lg border border-slate-200 hover:border-blue-300 hover:shadow-md transition-all duration-300 cursor-pointer bg-white/70 backdrop-blur-sm"
                   onClick={() => handleSearch('초본 발급 시 주민등록번호 누락된 경우 처리방법은?')}>
                <div className="flex flex-col items-center text-center space-y-2">
                  <div className="w-8 h-8 rounded-lg bg-blue-100 flex items-center justify-center group-hover:bg-blue-200 transition-colors">
                    <span className="text-lg">📄</span>
                  </div>
                  <h3 className="text-sm group-hover:text-blue-700 transition-colors">민원 처리</h3>
                  <p className="text-xs text-slate-600 leading-tight">초본 발급 시 주민등록번호 누락 처리법</p>
                </div>
              </div>
              
              <div className="group p-4 rounded-lg border border-slate-200 hover:border-blue-300 hover:shadow-md transition-all duration-300 cursor-pointer bg-white/70 backdrop-blur-sm"
                   onClick={() => handleSearch('건축 허가 신청 시 필요한 서류는 무엇인가요?')}>
                <div className="flex flex-col items-center text-center space-y-2">
                  <div className="w-8 h-8 rounded-lg bg-green-100 flex items-center justify-center group-hover:bg-green-200 transition-colors">
                    <span className="text-lg">🏗️</span>
                  </div>
                  <h3 className="text-sm group-hover:text-blue-700 transition-colors">건축 허가</h3>
                  <p className="text-xs text-slate-600 leading-tight">건축 허가 신청 필요 서류</p>
                </div>
              </div>
              
              <div className="group p-4 rounded-lg border border-slate-200 hover:border-blue-300 hover:shadow-md transition-all duration-300 cursor-pointer bg-white/70 backdrop-blur-sm"
                   onClick={() => handleSearch('사업자등록 변경신고 기한은 언제까지인가요?')}>
                <div className="flex flex-col items-center text-center space-y-2">
                  <div className="w-8 h-8 rounded-lg bg-yellow-100 flex items-center justify-center group-hover:bg-yellow-200 transition-colors">
                    <span className="text-lg">💼</span>
                  </div>
                  <h3 className="text-sm group-hover:text-blue-700 transition-colors">사업자 등록</h3>
                  <p className="text-xs text-slate-600 leading-tight">사업자등록 변경신고 기한</p>
                </div>
              </div>
              
              <div className="group p-4 rounded-lg border border-slate-200 hover:border-blue-300 hover:shadow-md transition-all duration-300 cursor-pointer bg-white/70 backdrop-blur-sm"
                   onClick={() => handleSearch('지방세 납부 연체 시 가산금은 어떻게 계산되나요?')}>
                <div className="flex flex-col items-center text-center space-y-2">
                  <div className="w-8 h-8 rounded-lg bg-purple-100 flex items-center justify-center group-hover:bg-purple-200 transition-colors">
                    <span className="text-lg">💰</span>
                  </div>
                  <h3 className="text-sm group-hover:text-blue-700 transition-colors">지방세</h3>
                  <p className="text-xs text-slate-600 leading-tight">지방세 연체 가산금 계산</p>
                </div>
              </div>
            </div>
            
            {searchHistory.length > 0 && (
              <div className="border-t border-slate-200 pt-3 max-w-2xl mx-auto">
                <RecentQueries 
                  queries={searchHistory}
                  onSelect={handleSelectFromHistory}
                  compact={true}
                />
              </div>
            )}
          </div>
        </div>
      ) : (
        // Search results page
        <div className="container mx-auto px-4 py-6 max-w-4xl">
          <div className="space-y-6">
            <SearchInterface onSearch={handleSearch} isLoading={isLoading} variant="compact" />
            
            {currentResult && (
              <AnswerDisplay 
                question={currentResult.question}
                answer={currentResult.answer}
                sources={currentResult.sources}
                timestamp={currentResult.timestamp}
                averageAccuracy={currentResult.averageAccuracy}
              />
            )}
            
            {isLoading && (
              <div className="space-y-4 bg-white/70 backdrop-blur-sm p-6 rounded-xl">
                <div className="animate-pulse space-y-4">
                  <div className="h-4 bg-slate-200 rounded w-3/4"></div>
                  <div className="h-4 bg-slate-200 rounded w-1/2"></div>
                  <div className="h-4 bg-slate-200 rounded w-2/3"></div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}