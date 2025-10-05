import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { History, MessageSquare } from 'lucide-react';

interface SearchResult {
  id: string;
  question: string;
  answer: string;
  sources: any[];
  timestamp: Date;
}

interface RecentQueriesProps {
  queries: SearchResult[];
  onSelect: (result: SearchResult) => void;
  compact?: boolean;
}

export function RecentQueries({ queries, onSelect, compact = false }: RecentQueriesProps) {
  const formatTime = (date: Date) => {
    const now = new Date();
    const diffMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60));
    
    if (diffMinutes < 1) return '방금 전';
    if (diffMinutes < 60) return `${diffMinutes}분 전`;
    if (diffMinutes < 1440) return `${Math.floor(diffMinutes / 60)}시간 전`;
    return `${Math.floor(diffMinutes / 1440)}일 전`;
  };

  const truncateText = (text: string, maxLength: number) => {
    if (text.length <= maxLength) return text;
    return text.slice(0, maxLength) + '...';
  };

  if (queries.length === 0) {
    return null;
  }

  if (compact) {
    return (
      <div className="space-y-2">
        <h3 className="flex items-center gap-2 text-slate-700 text-sm">
          <History className="w-3 h-3 text-blue-600" />
          최근 검색
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {queries.slice(0, 2).map((query) => (
            <Button
              key={query.id}
              variant="ghost"
              className="justify-start p-3 h-auto text-left bg-white/50 hover:bg-white/80 border border-slate-200 rounded-lg transition-all"
              onClick={() => onSelect(query)}
            >
              <div className="w-full">
                <p className="text-xs text-left leading-tight text-slate-700">
                  {truncateText(query.question, 40)}
                </p>
                <p className="text-xs text-slate-500 text-left">
                  {formatTime(query.timestamp)}
                </p>
              </div>
            </Button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <History className="w-4 h-4" />
          최근 검색 ({queries.length})
        </CardTitle>
        <p className="text-xs text-muted-foreground">
          이전 검색 결과를 다시 확인할 수 있습니다.
        </p>
      </CardHeader>
      <CardContent className="space-y-3">
        {queries.map((query) => (
          <Button
            key={query.id}
            variant="ghost"
            className="w-full h-auto p-3 justify-start text-left hover:bg-muted/50"
            onClick={() => onSelect(query)}
          >
            <div className="space-y-2 w-full">
              <div className="flex items-start gap-2">
                <MessageSquare className="w-3 h-3 mt-1 text-primary flex-shrink-0" />
                <p className="text-xs leading-relaxed">
                  {truncateText(query.question, 80)}
                </p>
              </div>
              
              <div className="flex items-center justify-between text-xs text-muted-foreground">
                <span>{query.sources.length}개 문서</span>
                <span>{formatTime(query.timestamp)}</span>
              </div>
            </div>
          </Button>
        ))}
        
        {queries.length > 5 && (
          <div className="text-center pt-2 border-t">
            <Button variant="ghost" size="sm" className="text-xs">
              더 보기
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}