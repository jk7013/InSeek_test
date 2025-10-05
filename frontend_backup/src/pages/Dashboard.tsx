import React from 'react';
import { 
  DocumentTextIcon, 
  BuildingOfficeIcon, 
  MagnifyingGlassIcon, 
  CheckCircleIcon 
} from '@heroicons/react/24/outline';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface StatItemType {
  name: string;
  value: string;
  icon: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  change: string;
  changeType: 'positive' | 'negative';
}

interface ChartDataType {
  name: string;
  searches: number;
  notifications: number;
}

interface RecentSearchType {
  query: string;
  user: string;
  time: string;
}

interface RecentNotificationType {
  type: string;
  message: string;
  time: string;
}

const Dashboard: React.FC = () => {
  const stats: StatItemType[] = [
    { name: '총 문서 수', value: '6,000+', icon: DocumentTextIcon, change: '+12%', changeType: 'positive' },
    { name: '지자체 수', value: '10개', icon: BuildingOfficeIcon, change: '+2', changeType: 'positive' },
    { name: '검색 횟수', value: '1,234', icon: MagnifyingGlassIcon, change: '+8%', changeType: 'positive' },
    { name: '시스템 상태', value: '정상', icon: CheckCircleIcon, change: '100%', changeType: 'positive' },
  ];

  const chartData: ChartDataType[] = [
    { name: '1월 1일', searches: 12, notifications: 3 },
    { name: '1월 2일', searches: 15, notifications: 5 },
    { name: '1월 3일', searches: 8, notifications: 2 },
    { name: '1월 4일', searches: 20, notifications: 7 },
    { name: '1월 5일', searches: 18, notifications: 4 },
  ];

  const recentSearches: RecentSearchType[] = [
    { query: '지방자치법', user: '김철수', time: '2분 전' },
    { query: '행정규칙', user: '이영희', time: '5분 전' },
    { query: '복지정책', user: '박민수', time: '10분 전' },
  ];

  const recentNotifications: RecentNotificationType[] = [
    { type: '시스템 알림', message: '새로운 법령이 업데이트되었습니다.', time: '1분 전' },
    { type: '작업 완료', message: '문서 분석이 완료되었습니다.', time: '3분 전' },
    { type: '오류 알림', message: '연결 상태를 확인해주세요.', time: '15분 전' },
  ];

  return (
    <div className="space-y-6">
      {/* 헤더 */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">대시보드</h1>
        <p className="mt-1 text-sm text-gray-500">
          InSeek 시스템의 전반적인 현황을 확인하세요
        </p>
      </div>

      {/* 통계 카드 */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((item) => (
          <div key={item.name} className="card">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <item.icon className="h-8 w-8 text-primary-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">{item.name}</p>
                <p className="text-2xl font-semibold text-gray-900">{item.value}</p>
                <p className={`text-sm ${
                  item.changeType === 'positive' ? 'text-green-600' : 'text-red-600'
                }`}>
                  {item.change}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* 차트 */}
      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">최근 활동</h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Line 
                type="monotone" 
                dataKey="searches" 
                stroke="#3b82f6" 
                strokeWidth={2}
                name="검색 횟수"
              />
              <Line 
                type="monotone" 
                dataKey="notifications" 
                stroke="#10b981" 
                strokeWidth={2}
                name="알림 전송"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* 최근 활동 목록 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">최근 검색</h3>
          <div className="space-y-3">
            {recentSearches.map((item, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">{item.query}</p>
                  <p className="text-sm text-gray-500">{item.user}</p>
                </div>
                <span className="text-sm text-gray-400">{item.time}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">최근 알림</h3>
          <div className="space-y-3">
            {recentNotifications.map((item, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">{item.type}</p>
                  <p className="text-sm text-gray-500">{item.message}</p>
                </div>
                <span className="text-sm text-gray-400">{item.time}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 시스템 상태 */}
      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">시스템 상태</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center p-4 bg-green-50 rounded-lg">
            <CheckCircleIcon className="h-8 w-8 text-green-600 mx-auto mb-2" />
            <p className="font-medium text-green-900">데이터베이스</p>
            <p className="text-sm text-green-600">정상</p>
          </div>
          <div className="text-center p-4 bg-green-50 rounded-lg">
            <CheckCircleIcon className="h-8 w-8 text-green-600 mx-auto mb-2" />
            <p className="font-medium text-green-900">벡터 DB</p>
            <p className="text-sm text-green-600">정상</p>
          </div>
          <div className="text-center p-4 bg-green-50 rounded-lg">
            <CheckCircleIcon className="h-8 w-8 text-green-600 mx-auto mb-2" />
            <p className="font-medium text-green-900">AI 서비스</p>
            <p className="text-sm text-green-600">정상</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

