"""
법령 데이터 워크플로우 서비스
국가법령센터 데이터 수집부터 Confluence 업로드까지의 전체 프로세스를 관리합니다.
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

from .law_data_service import LawDataService
from .confluence_service import ConfluenceService

logger = logging.getLogger(__name__)


class LawWorkflowService:
    """법령 데이터 워크플로우 서비스"""
    
    def __init__(self, 
                 confluence_base_url: str,
                 confluence_username: str,
                 confluence_api_token: str,
                 download_dir: str = "./data/laws"):
        self.law_service = LawDataService(download_dir)
        self.confluence_service = ConfluenceService(
            confluence_base_url, 
            confluence_username, 
            confluence_api_token
        )
        self.workflow_dir = Path("./data/workflows")
        self.workflow_dir.mkdir(parents=True, exist_ok=True)
    
    async def execute_full_workflow(self, 
                                  keywords: List[str],
                                  space_key: str,
                                  max_per_keyword: int = 10) -> Dict:
        """전체 워크플로우 실행"""
        workflow_id = f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        workflow_result = {
            'workflow_id': workflow_id,
            'start_time': datetime.now().isoformat(),
            'keywords': keywords,
            'space_key': space_key,
            'max_per_keyword': max_per_keyword,
            'status': 'running',
            'steps': []
        }
        
        try:
            logger.info(f"워크플로우 시작: {workflow_id}")
            
            # 1단계: 법령 데이터 수집
            step1_result = await self._step1_collect_law_data(keywords, max_per_keyword)
            workflow_result['steps'].append({
                'step': 1,
                'name': '법령 데이터 수집',
                'status': 'completed',
                'result': step1_result
            })
            
            if not step1_result['downloaded_files']:
                workflow_result['status'] = 'failed'
                workflow_result['error'] = '법령 데이터 수집 실패'
                return workflow_result
            
            # 2단계: Confluence 업로드
            step2_result = await self._step2_upload_to_confluence(
                space_key, 
                step1_result['downloaded_files']
            )
            workflow_result['steps'].append({
                'step': 2,
                'name': 'Confluence 업로드',
                'status': 'completed',
                'result': step2_result
            })
            
            # 3단계: 결과 정리 및 저장
            step3_result = await self._step3_finalize_workflow(workflow_result)
            workflow_result['steps'].append({
                'step': 3,
                'name': '워크플로우 완료',
                'status': 'completed',
                'result': step3_result
            })
            
            workflow_result['status'] = 'completed'
            workflow_result['end_time'] = datetime.now().isoformat()
            
            logger.info(f"워크플로우 완료: {workflow_id}")
            
        except Exception as e:
            workflow_result['status'] = 'failed'
            workflow_result['error'] = str(e)
            workflow_result['end_time'] = datetime.now().isoformat()
            logger.error(f"워크플로우 실패: {workflow_id} - {e}")
        
        # 워크플로우 결과 저장
        await self._save_workflow_result(workflow_result)
        
        return workflow_result
    
    async def _step1_collect_law_data(self, keywords: List[str], 
                                     max_per_keyword: int) -> Dict:
        """1단계: 법령 데이터 수집"""
        logger.info("1단계: 법령 데이터 수집 시작")
        
        try:
            # 법령 일괄 다운로드
            downloaded_files = await self.law_service.batch_download_laws(
                keywords, max_per_keyword
            )
            
            result = {
                'keywords_processed': len(keywords),
                'files_downloaded': len(downloaded_files),
                'downloaded_files': downloaded_files,
                'download_dir': str(self.law_service.download_dir)
            }
            
            logger.info(f"1단계 완료: {len(downloaded_files)}개 파일 다운로드")
            return result
            
        except Exception as e:
            logger.error(f"1단계 실패: {e}")
            raise
    
    async def _step2_upload_to_confluence(self, space_key: str, 
                                         laws_data: List[Dict]) -> Dict:
        """2단계: Confluence 업로드"""
        logger.info("2단계: Confluence 업로드 시작")
        
        try:
            # Confluence에 일괄 업로드
            uploaded_pages = await self.confluence_service.batch_upload_laws(
                space_key, laws_data
            )
            
            result = {
                'laws_processed': len(laws_data),
                'pages_created': len(uploaded_pages),
                'uploaded_pages': uploaded_pages,
                'space_key': space_key
            }
            
            logger.info(f"2단계 완료: {len(uploaded_pages)}개 페이지 생성")
            return result
            
        except Exception as e:
            logger.error(f"2단계 실패: {e}")
            raise
    
    async def _step3_finalize_workflow(self, workflow_result: Dict) -> Dict:
        """3단계: 워크플로우 완료 및 정리"""
        logger.info("3단계: 워크플로우 완료 처리")
        
        try:
            # 오래된 파일 정리 (30일 이상)
            self.law_service.cleanup_old_files(days=30)
            
            # 결과 요약 생성
            summary = {
                'total_keywords': len(workflow_result['keywords']),
                'total_files_downloaded': len(workflow_result['steps'][0]['result']['downloaded_files']),
                'total_pages_created': len(workflow_result['steps'][1]['result']['uploaded_pages']),
                'workflow_duration': self._calculate_duration(
                    workflow_result['start_time'], 
                    workflow_result['end_time']
                )
            }
            
            result = {
                'summary': summary,
                'cleanup_completed': True,
                'files_cleaned': True
            }
            
            logger.info("3단계 완료: 워크플로우 정리 완료")
            return result
            
        except Exception as e:
            logger.error(f"3단계 실패: {e}")
            raise
    
    async def _save_workflow_result(self, workflow_result: Dict):
        """워크플로우 결과 저장"""
        try:
            filename = f"{workflow_result['workflow_id']}.json"
            filepath = self.workflow_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(workflow_result, f, ensure_ascii=False, indent=2)
            
            logger.info(f"워크플로우 결과 저장: {filepath}")
            
        except Exception as e:
            logger.error(f"워크플로우 결과 저장 실패: {e}")
    
    def _calculate_duration(self, start_time: str, end_time: str) -> str:
        """워크플로우 소요 시간 계산"""
        try:
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
            duration = end - start
            
            hours = duration.total_seconds() // 3600
            minutes = (duration.total_seconds() % 3600) // 60
            seconds = duration.total_seconds() % 60
            
            if hours > 0:
                return f"{int(hours)}시간 {int(minutes)}분 {int(seconds)}초"
            elif minutes > 0:
                return f"{int(minutes)}분 {int(seconds)}초"
            else:
                return f"{int(seconds)}초"
                
        except Exception:
            return "계산 불가"
    
    async def get_workflow_status(self, workflow_id: str) -> Optional[Dict]:
        """워크플로우 상태 조회"""
        try:
            filepath = self.workflow_dir / f"{workflow_id}.json"
            if filepath.exists():
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return None
        except Exception as e:
            logger.error(f"워크플로우 상태 조회 실패: {e}")
            return None
    
    def get_all_workflows(self) -> List[Dict]:
        """모든 워크플로우 조회"""
        workflows = []
        
        try:
            for filepath in self.workflow_dir.glob("*.json"):
                with open(filepath, 'r', encoding='utf-8') as f:
                    workflow = json.load(f)
                    workflows.append(workflow)
            
            # 시작 시간 기준으로 정렬 (최신순)
            workflows.sort(key=lambda x: x.get('start_time', ''), reverse=True)
            
        except Exception as e:
            logger.error(f"워크플로우 목록 조회 실패: {e}")
        
        return workflows
    
    async def retry_failed_workflow(self, workflow_id: str) -> Optional[Dict]:
        """실패한 워크플로우 재시도"""
        try:
            original_workflow = await self.get_workflow_status(workflow_id)
            if not original_workflow or original_workflow['status'] != 'failed':
                logger.error(f"재시도할 수 없는 워크플로우: {workflow_id}")
                return None
            
            # 실패한 단계부터 재시도
            failed_step = None
            for step in original_workflow['steps']:
                if step['status'] == 'failed':
                    failed_step = step['step']
                    break
            
            if failed_step == 1:
                # 1단계부터 재시도
                return await self.execute_full_workflow(
                    original_workflow['keywords'],
                    original_workflow['space_key'],
                    original_workflow['max_per_keyword']
                )
            elif failed_step == 2:
                # 2단계부터 재시도
                step1_result = original_workflow['steps'][0]['result']
                step2_result = await self._step2_upload_to_confluence(
                    original_workflow['space_key'],
                    step1_result['downloaded_files']
                )
                
                # 나머지 단계 실행
                workflow_result = original_workflow.copy()
                workflow_result['steps'][1] = {
                    'step': 2,
                    'name': 'Confluence 업로드',
                    'status': 'completed',
                    'result': step2_result
                }
                
                step3_result = await self._step3_finalize_workflow(workflow_result)
                workflow_result['steps'][2] = {
                    'step': 3,
                    'name': '워크플로우 완료',
                    'status': 'completed',
                    'result': step3_result
                }
                
                workflow_result['status'] = 'completed'
                workflow_result['end_time'] = datetime.now().isoformat()
                
                await self._save_workflow_result(workflow_result)
                return workflow_result
            
        except Exception as e:
            logger.error(f"워크플로우 재시도 실패: {workflow_id} - {e}")
        
        return None


# 사용 예시
async def main():
    # 워크플로우 서비스 초기화
    workflow_service = LawWorkflowService(
        confluence_base_url="https://your-domain.atlassian.net/wiki",
        confluence_username="your-email@domain.com",
        confluence_api_token="your-api-token"
    )
    
    # 워크플로우 실행
    keywords = ["지방자치", "행정규칙", "지방공무원"]
    result = await workflow_service.execute_full_workflow(
        keywords=keywords,
        space_key="TEAM",
        max_per_keyword=5
    )
    
    print(f"워크플로우 결과: {result['status']}")
    print(f"생성된 페이지: {result['steps'][1]['result']['pages_created']}개")


if __name__ == "__main__":
    asyncio.run(main())

