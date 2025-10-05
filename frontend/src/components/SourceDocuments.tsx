import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { FileText, TrendingUp } from 'lucide-react';

interface Source {
  id: string;
  title: string;
  content: string;
  article: string;
  confidence: number;
}

interface SourceDocumentsProps {
  sources: Source[];
}

export function SourceDocuments({ sources }: SourceDocumentsProps) {
  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.9) return 'bg-green-500';
    if (confidence >= 0.8) return 'bg-yellow-500';
    return 'bg-gray-500';
  };

  const getConfidenceText = (confidence: number) => {
    if (confidence >= 0.9) return '높음';
    if (confidence >= 0.8) return '보통';
    return '낮음';
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <FileText className="w-5 h-5 text-primary" />
          참조 문서 ({sources.length}개)
        </CardTitle>
        <p className="text-sm text-muted-foreground">
          AI 답변의 근거가 된 자치법규 문서들입니다.
        </p>
      </CardHeader>
      <CardContent className="space-y-4">
        {sources.map((source, index) => (
          <div 
            key={source.id}
            className="p-4 border rounded-lg hover:bg-muted/30 transition-colors"
          >
            <div className="flex items-start justify-between mb-3">
              <div className="space-y-1">
                <h4 className="text-sm">{source.title}</h4>
                <Badge variant="outline" className="text-xs">
                  {source.article}
                </Badge>
              </div>
              <div className="flex items-center gap-2">
                <div className="flex items-center gap-1">
                  <TrendingUp className="w-3 h-3" />
                  <span className="text-xs text-muted-foreground">관련도</span>
                </div>
                <div className="flex items-center gap-1">
                  <div 
                    className={`w-2 h-2 rounded-full ${getConfidenceColor(source.confidence)}`} 
                  />
                  <span className="text-xs">
                    {getConfidenceText(source.confidence)} ({Math.round(source.confidence * 100)}%)
                  </span>
                </div>
              </div>
            </div>
            
            <div className="text-sm leading-relaxed p-3 bg-muted/20 rounded border-l-2 border-l-primary/30">
              {source.content}
            </div>
          </div>
        ))}
        
        <div className="text-xs text-muted-foreground text-center pt-2 border-t">
          * 관련도는 질문과 법규 조항의 의미적 유사성을 나타냅니다.
        </div>
      </CardContent>
    </Card>
  );
}