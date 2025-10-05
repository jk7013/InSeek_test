import React, { useState } from 'react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Search, Loader2 } from 'lucide-react';

interface SearchInterfaceProps {
  onSearch: (question: string) => void;
  isLoading: boolean;
  variant?: 'large' | 'compact';
}

export function SearchInterface({ onSearch, isLoading, variant = 'large' }: SearchInterfaceProps) {
  const [question, setQuestion] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (question.trim() && !isLoading) {
      onSearch(question.trim());
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  if (variant === 'large') {
    return (
      <div className="space-y-3">
        <form onSubmit={handleSubmit} className="relative">
          <Textarea
            id="question"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="자치법규에 대해 질문해보세요..."
            className="min-h-[100px] resize-none text-base pr-14 border-2 border-slate-200 focus:border-blue-500 rounded-xl bg-white/70 backdrop-blur-sm shadow-lg"
            disabled={isLoading}
          />
          <Button 
            type="submit" 
            disabled={!question.trim() || isLoading}
            className="absolute bottom-3 right-3 h-10 w-10 p-0 rounded-lg bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 shadow-lg"
          >
            {isLoading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Search className="w-4 h-4" />
            )}
          </Button>
        </form>
        
        {isLoading && (
          <div className="flex items-center justify-center space-x-3 py-4 bg-white/70 backdrop-blur-sm rounded-xl">
            <div className="flex space-x-1">
              <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-green-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
              <div className="w-2 h-2 bg-yellow-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
            </div>
            <span className="text-sm text-slate-600">AI가 답변을 생성하고 있습니다...</span>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="bg-white/70 backdrop-blur-sm rounded-xl border border-slate-200 p-4 shadow-lg">
      <form onSubmit={handleSubmit} className="flex gap-3">
        <Textarea
          id="question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="추가 질문하기..."
          className="min-h-[50px] resize-none flex-1 border-slate-200 focus:border-blue-500"
          disabled={isLoading}
        />
        <Button 
          type="submit" 
          disabled={!question.trim() || isLoading}
          className="h-[50px] px-6 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800"
        >
          {isLoading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Search className="w-4 h-4" />
          )}
        </Button>
      </form>
    </div>
  );
}