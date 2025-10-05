import React from 'react';
import { Sparkles } from 'lucide-react';
import exampleImage from '../assets/b85e7d1460d24357a119a46a574f3fd20c7247c0.png';

export function Header() {
  return (
    <header className="border-b bg-white/80 backdrop-blur-sm sticky top-0 z-50 shadow-sm">
      <div className="container mx-auto px-4 py-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="relative">
              <img 
                src={exampleImage} 
                alt="INSEEK Logo" 
                className="h-8 w-auto"
              />
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2 text-xs text-muted-foreground">
              <div className="w-2 h-2 rounded-full bg-gradient-to-r from-yellow-500 via-green-500 to-blue-500"></div>
              <span>AI 기반 법규 검색</span>
            </div>
          </div>
        </div>
      </div>
      
      {/* Brand gradient line */}
      <div className="h-0.5 bg-gradient-to-r from-yellow-500 via-green-500 to-blue-500"></div>
    </header>
  );
}