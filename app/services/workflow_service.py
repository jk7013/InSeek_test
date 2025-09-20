"""
통합 워크플로우 서비스
"""

import uuid
from typing import Dict, List, Any, Optional
from loguru import logger

from app.services.rag_service import RAGService
from app.services.agent_service import AgentService


class WorkflowService:
    """통합 워크플로우 서비스 클래스"""
    
    def __init__(self):
        self.rag_service = RAGService()
        self.agent_service = AgentService()
    
    async def integrate_workflow(
        self,
        user_id: str,
        task_type: str,
        description: str,
        priority: str = "medium"
    ) -> Dict[str, Any]:
        """
        RAG + Agent 통합 워크플로우 실행
        
        Args:
            user_id: 사용자 ID
            task_type: 작업 유형
            description: 작업 설명
            priority: 우선순위
            
        Returns:
            통합 워크플로우 결과
        """
        try:
            workflow_id = str(uuid.uuid4())
            
            # 1. RAG 검색 실행
            rag_results = await self.rag_service.search(
                query=description,
                limit=5
            )
            
            # 2. Agent 추천 생성
            agent_recommendations = await self.agent_service.assist_project(
                project_id=workflow_id,
                task_description=description,
                priority=priority
            )
            
            # 3. 통합 솔루션 생성
            integrated_solution = await self._generate_integrated_solution(
                rag_results=rag_results,
                agent_recommendations=agent_recommendations,
                task_type=task_type
            )
            
            return {
                "workflow_id": workflow_id,
                "rag_results": rag_results,
                "agent_recommendations": agent_recommendations,
                "integrated_solution": integrated_solution
            }
            
        except Exception as e:
            logger.error(f"Workflow integration failed: {e}")
            raise
    
    async def analyze_daily_report(
        self,
        user_id: str,
        report_date: str,
        content: str
    ) -> Dict[str, Any]:
        """
        일일보고 분석 및 리소스 추천
        
        Args:
            user_id: 사용자 ID
            report_date: 보고 날짜
            content: 보고 내용
            
        Returns:
            분석 결과 및 추천
        """
        try:
            # 1. 보고서 내용 분석
            analysis = await self._analyze_report_content(content)
            
            # 2. 관련 리소스 검색
            resources = await self._find_related_resources(content)
            
            # 3. 추천사항 생성
            recommendations = await self._generate_recommendations(content)
            
            # 4. 우선순위 작업 추출
            priority_tasks = await self._extract_priority_tasks(content)
            
            return {
                "analysis": analysis,
                "recommendations": recommendations,
                "resources": resources,
                "priority_tasks": priority_tasks
            }
            
        except Exception as e:
            logger.error(f"Daily report analysis failed: {e}")
            raise
    
    async def recommend_resources(
        self,
        user_id: str,
        task_type: str
    ) -> List[Dict[str, Any]]:
        """
        맞춤형 리소스 추천
        
        Args:
            user_id: 사용자 ID
            task_type: 작업 유형
            
        Returns:
            추천 리소스 목록
        """
        try:
            # 사용자 프로필 기반 추천
            user_profile = await self._get_user_profile(user_id)
            
            # 작업 유형별 리소스 매칭
            resources = await self._match_resources_by_task_type(task_type, user_profile)
            
            return resources
            
        except Exception as e:
            logger.error(f"Resource recommendation failed: {e}")
            raise
    
    async def match_similar_issues(
        self,
        description: str,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        유사 이슈 매칭
        
        Args:
            description: 이슈 설명
            category: 카테고리 (선택사항)
            
        Returns:
            유사 이슈 목록
        """
        try:
            # RAG 검색으로 유사 이슈 찾기
            search_results = await self.rag_service.search(
                query=description,
                category=category,
                limit=10
            )
            
            # 유사도 기반 필터링
            similar_issues = []
            for result in search_results["documents"]:
                if result.get("score", 0) > 0.7:  # 임계값
                    similar_issues.append({
                        "title": result.get("title", ""),
                        "description": result.get("content", ""),
                        "similarity": result.get("score", 0),
                        "solution": "해결 방법 예시"
                    })
            
            return similar_issues
            
        except Exception as e:
            logger.error(f"Issue matching failed: {e}")
            raise
    
    async def suggest_priorities(
        self,
        user_id: str,
        tasks: List[str]
    ) -> List[Dict[str, Any]]:
        """
        업무 우선순위 제안
        
        Args:
            user_id: 사용자 ID
            tasks: 작업 목록
            
        Returns:
            우선순위 제안
        """
        try:
            priorities = []
            
            for i, task in enumerate(tasks):
                # 작업 복잡도 분석
                complexity = await self._analyze_task_complexity(task)
                
                # 사용자 프로필 고려
                user_profile = await self._get_user_profile(user_id)
                
                # 우선순위 계산
                priority_score = await self._calculate_priority_score(
                    task=task,
                    complexity=complexity,
                    user_profile=user_profile
                )
                
                priorities.append({
                    "task": task,
                    "priority": priority_score,
                    "complexity": complexity,
                    "estimated_time": "2시간"  # 임시 값
                })
            
            # 우선순위별 정렬
            priorities.sort(key=lambda x: x["priority"], reverse=True)
            
            return priorities
            
        except Exception as e:
            logger.error(f"Priority suggestion failed: {e}")
            raise
    
    async def _generate_integrated_solution(
        self,
        rag_results: Dict[str, Any],
        agent_recommendations: Dict[str, Any],
        task_type: str
    ) -> str:
        """통합 솔루션 생성"""
        solution = f"작업 유형 '{task_type}'에 대한 통합 솔루션:\n\n"
        
        # RAG 결과 활용
        if rag_results.get("documents"):
            solution += "📚 관련 문서:\n"
            for doc in rag_results["documents"][:3]:
                solution += f"- {doc.get('title', 'N/A')}\n"
            solution += "\n"
        
        # Agent 추천 활용
        if agent_recommendations.get("next_steps"):
            solution += "🎯 다음 단계:\n"
            for step in agent_recommendations["next_steps"]:
                solution += f"- {step}\n"
        
        return solution
    
    async def _analyze_report_content(self, content: str) -> str:
        """보고서 내용 분석"""
        # 간단한 키워드 분석
        keywords = ["완료", "진행중", "지연", "문제", "해결"]
        analysis = "보고서 분석 결과:\n"
        
        for keyword in keywords:
            if keyword in content:
                analysis += f"- {keyword} 관련 내용 발견\n"
        
        return analysis
    
    async def _find_related_resources(self, content: str) -> List[str]:
        """관련 리소스 검색"""
        # 임시 리소스 목록
        return [
            "관련 법규 문서",
            "유사 사례 보고서",
            "참고 자료",
            "가이드라인"
        ]
    
    async def _generate_recommendations(self, content: str) -> str:
        """추천사항 생성"""
        return "보고서 내용을 바탕으로 한 추천사항:\n- 효율성 개선 방안 검토\n- 자동화 도입 고려\n- 팀 협업 강화"
    
    async def _extract_priority_tasks(self, content: str) -> List[str]:
        """우선순위 작업 추출"""
        return [
            "긴급 처리 필요 사항",
            "주요 프로젝트 진행",
            "팀 협업 작업"
        ]
    
    async def _get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """사용자 프로필 조회"""
        # 임시 사용자 프로필
        return {
            "department": "행정과",
            "role": "주무관",
            "interests": ["행정일반", "복지보건"],
            "experience_level": "중급"
        }
    
    async def _match_resources_by_task_type(
        self,
        task_type: str,
        user_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """작업 유형별 리소스 매칭"""
        # 임시 리소스 매칭
        return [
            {
                "title": f"{task_type} 관련 가이드",
                "type": "문서",
                "relevance": 0.9
            },
            {
                "title": "유사 작업 사례",
                "type": "사례",
                "relevance": 0.8
            }
        ]
    
    async def _analyze_task_complexity(self, task: str) -> str:
        """작업 복잡도 분석"""
        # 간단한 복잡도 분석
        if any(word in task for word in ["복잡", "어려운", "중요"]):
            return "높음"
        elif any(word in task for word in ["간단", "기본", "일반"]):
            return "낮음"
        else:
            return "보통"
    
    async def _calculate_priority_score(
        self,
        task: str,
        complexity: str,
        user_profile: Dict[str, Any]
    ) -> float:
        """우선순위 점수 계산"""
        # 간단한 우선순위 계산
        base_score = 0.5
        
        if complexity == "높음":
            base_score += 0.3
        elif complexity == "낮음":
            base_score -= 0.1
        
        if user_profile.get("role") == "팀장":
            base_score += 0.2
        
        return min(base_score, 1.0)


