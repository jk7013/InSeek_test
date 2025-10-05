import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { MessageSquare, Clock } from 'lucide-react';
import MarkdownViewer from './MarkdownViewer';

interface Source {
  id: string;
  title: string;
  content: string;
  article: string;
  confidence: number;
  accuracy?: number;
  confidence_level?: string;
}

interface AnswerDisplayProps {
  question: string;
  answer: string;
  sources: Source[];
  timestamp: Date;
  averageAccuracy?: number;
}

export function AnswerDisplay({ question, answer, sources, timestamp, averageAccuracy }: AnswerDisplayProps) {
  const formatTime = (date: Date) => {
    return new Intl.DateTimeFormat('ko-KR', {
      year: 'numeric',
      month: '2-digit', 
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    }).format(date);
  };

  const getSourcePreview = (source: Source, index: number) => (
    <span 
      key={source.id}
      className="inline-flex items-center gap-1 text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded ml-1 cursor-pointer hover:bg-blue-200 transition-colors"
      title={`${source.title} - ${source.article}`}
    >
      <span>{index + 1}</span>
    </span>
  );

  // Insert source citations in the answer
  const renderAnswerWithSources = () => {
    let answerWithSources = answer;
    sources.forEach((source, index) => {
      // Simple approach: add citation at the end of relevant sentences
      // In a real implementation, you'd want more sophisticated source attribution
    });
    
    return (
      <div className="space-y-4">
        <div className="text-lg leading-relaxed">
          <MarkdownViewer content={answer} />
          <div className="mt-2 flex flex-wrap gap-1">
            {sources.map((source, index) => getSourcePreview(source, index))}
          </div>
        </div>
        
        {/* Source documents */}
        <div className="space-y-3 pt-4 border-t border-slate-200">
          <div className="flex items-center gap-2">
            <span className="text-sm text-slate-600">출처</span>
          </div>
          {sources.map((source, index) => (
            <div key={source.id} className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 hover:bg-slate-100/50 transition-colors">
              <div className="flex items-start gap-3">
                <div className="flex items-center justify-center w-7 h-7 rounded-full bg-gradient-to-r from-blue-600 to-blue-700 text-white text-sm shadow-sm">
                  {index + 1}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-2">
                    <h4 className="text-sm text-slate-700">{source.title}</h4>
                    <div className="flex items-center gap-1 ml-auto">
                      <div className={`w-2 h-2 rounded-full ${source.accuracy && source.accuracy >= 70 ? 'bg-green-500' : source.accuracy && source.accuracy >= 50 ? 'bg-yellow-500' : 'bg-gray-500'}`} />
                      <span className="text-xs text-slate-500">
                        {source.accuracy ? `${Math.round(source.accuracy)}%` : `${Math.round(source.confidence * 100)}%`}
                      </span>
                    </div>
                  </div>
                  <p className="text-sm leading-relaxed text-slate-600">{source.content}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <div className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl border border-blue-200 shadow-sm">
        <p className="text-sm text-blue-700 mb-2">질문</p>
        <p className="text-slate-700">{question}</p>
      </div>
      
      <div className="bg-white/70 backdrop-blur-sm rounded-xl border border-slate-200 shadow-lg p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-gradient-to-r from-yellow-500 via-green-500 to-blue-500"></div>
              <Badge className="text-xs bg-gradient-to-r from-blue-600 to-blue-700 text-white border-0">AI 답변</Badge>
            </div>
            <Badge variant="outline" className="text-xs border-green-200 text-green-700 bg-green-50">
              신뢰도: {averageAccuracy ? `${Math.round(averageAccuracy)}%` : '95%'}
            </Badge>
          </div>
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Clock className="w-3 h-3" />
            {formatTime(timestamp)}
          </div>
        </div>
        
        {renderAnswerWithSources()}
      </div>
    </div>
  );
}