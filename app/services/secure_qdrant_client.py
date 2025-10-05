"""
보안 강화된 Qdrant 클라이언트
"""
import logging
from typing import Optional, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http import models

from app.core.secure_config import get_qdrant_url, get_qdrant_api_key, is_config_valid

logger = logging.getLogger(__name__)

class SecureQdrantClient:
    """보안 강화된 Qdrant 클라이언트"""
    
    def __init__(self, use_cloud: bool = True):
        self.use_cloud = use_cloud
        self._client: Optional[QdrantClient] = None
        self._initialized = False
    
    def _initialize_client(self):
        """클라이언트 초기화 (한 번만 실행)"""
        if self._initialized:
            return
        
        try:
            if self.use_cloud:
                # 클라우드 설정 검증
                if not is_config_valid():
                    raise ValueError("Qdrant Cloud 설정이 유효하지 않습니다.")
                
                self._client = QdrantClient(
                    url=get_qdrant_url(),
                    api_key=get_qdrant_api_key(),
                    check_compatibility=False
                )
                logger.info("Qdrant Cloud 클라이언트 초기화 완료")
            else:
                # 로컬 설정
                self._client = QdrantClient(
                    url="http://localhost:6333",
                    check_compatibility=False
                )
                logger.info("로컬 Qdrant 클라이언트 초기화 완료")
            
            self._initialized = True
            
        except Exception as e:
            logger.error(f"Qdrant 클라이언트 초기화 실패: {e}")
            raise
    
    @property
    def client(self) -> QdrantClient:
        """Qdrant 클라이언트 반환"""
        self._initialize_client()
        return self._client
    
    def get_collections(self) -> Dict[str, Any]:
        """컬렉션 목록 조회"""
        try:
            collections = self.client.get_collections()
            return {
                "success": True,
                "collections": collections.collections,
                "count": len(collections.collections)
            }
        except Exception as e:
            logger.error(f"컬렉션 조회 실패: {e}")
            return {
                "success": False,
                "error": str(e),
                "collections": [],
                "count": 0
            }
    
    def create_collection(self, name: str, vector_size: int = 128) -> Dict[str, Any]:
        """컬렉션 생성"""
        try:
            self.client.create_collection(
                collection_name=name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                )
            )
            logger.info(f"컬렉션 '{name}' 생성 성공")
            return {"success": True, "message": f"컬렉션 '{name}' 생성 완료"}
        except Exception as e:
            logger.error(f"컬렉션 생성 실패: {e}")
            return {"success": False, "error": str(e)}
    
    def delete_collection(self, name: str) -> Dict[str, Any]:
        """컬렉션 삭제"""
        try:
            self.client.delete_collection(name)
            logger.info(f"컬렉션 '{name}' 삭제 성공")
            return {"success": True, "message": f"컬렉션 '{name}' 삭제 완료"}
        except Exception as e:
            logger.error(f"컬렉션 삭제 실패: {e}")
            return {"success": False, "error": str(e)}
    
    def get_connection_info(self) -> Dict[str, Any]:
        """연결 정보 반환 (보안 강화)"""
        try:
            if self.use_cloud:
                from app.core.secure_config import get_qdrant_config
                config = get_qdrant_config()
                return {
                    "type": "cloud",
                    "url": config["url"],
                    "api_key": config["api_key"],  # 마스킹된 버전
                    "status": "connected" if is_config_valid() else "invalid"
                }
            else:
                return {
                    "type": "local",
                    "url": "http://localhost:6333",
                    "api_key": None,
                    "status": "connected"
                }
        except Exception as e:
            return {
                "type": "unknown",
                "url": "unknown",
                "api_key": "unknown",
                "status": "error",
                "error": str(e)
            }

# 전역 클라이언트 인스턴스들
cloud_client = SecureQdrantClient(use_cloud=True)
local_client = SecureQdrantClient(use_cloud=False)

# 편의 함수들
def get_cloud_client() -> SecureQdrantClient:
    """클라우드 클라이언트 반환"""
    return cloud_client

def get_local_client() -> SecureQdrantClient:
    """로컬 클라이언트 반환"""
    return local_client




