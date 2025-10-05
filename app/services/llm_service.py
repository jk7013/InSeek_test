"""
LLM (Large Language Model) 서비스
로컬 Qwen 2.5 32B와 API LLM을 통합 관리
"""

import os
from typing import Optional, Dict, Any
from loguru import logger

from app.core.config import settings


class LLMService:
    """LLM 서비스 클래스"""
    
    def __init__(self):
        self.llm_type = settings.LLM_TYPE
        self.llm = None
        self._initialize_llm()
    
    def _initialize_llm(self):
        """LLM 초기화"""
        try:
            if self.llm_type == "local":
                self._initialize_local_llm()
            else:
                self._initialize_api_llm()
                
            logger.info(f"LLM initialized: {self.llm_type}")
            
        except Exception as e:
            logger.error(f"LLM initialization failed: {e}")
            raise
    
    def _initialize_local_llm(self):
        """로컬 LLM 초기화 (Qwen 2.5 32B)"""
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM
            import torch
            
            model_path = settings.QWEN_MODEL_PATH
            if not model_path or not os.path.exists(model_path):
                raise ValueError(f"Qwen model path not found: {model_path}")
            
            # 토크나이저 로드
            tokenizer = AutoTokenizer.from_pretrained(
                model_path,
                trust_remote_code=True
            )
            
            # 모델 로드
            device = settings.LOCAL_LLM_DEVICE
            if device == "cuda" and not torch.cuda.is_available():
                logger.warning("CUDA not available, falling back to CPU")
                device = "cpu"
            
            model = AutoModelForCausalLM.from_pretrained(
                model_path,
                torch_dtype=torch.float16,
                device_map=device,
                trust_remote_code=True
            )
            
            self.llm = {
                "model": model,
                "tokenizer": tokenizer,
                "device": device
            }
            
        except ImportError:
            logger.error("Transformers library not available for local LLM")
            raise
        except Exception as e:
            logger.error(f"Local LLM initialization failed: {e}")
            raise
    
    def _initialize_api_llm(self):
        """API LLM 초기화"""
        try:
            if settings.GEMINI_API_KEY:
                import google.generativeai as genai
                genai.configure(api_key=settings.GEMINI_API_KEY)
                self.llm = genai.GenerativeModel(settings.GEMINI_MODEL)
                self.api_type = "gemini"
            elif settings.OPENAI_API_KEY:
                from openai import OpenAI
                self.llm = OpenAI(api_key=settings.OPENAI_API_KEY)
                self.api_type = "openai"
            elif settings.ANTHROPIC_API_KEY:
                import anthropic
                self.llm = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
                self.api_type = "anthropic"
            else:
                raise ValueError("No API key configured")
                
        except ImportError:
            logger.error("Required API library not available")
            raise
        except Exception as e:
            logger.error(f"API LLM initialization failed: {e}")
            raise
    
    async def generate_response(
        self,
        query: str,
        context: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        LLM 응답 생성
        
        Args:
            query: 사용자 질문
            context: 컨텍스트 (RAG용)
            max_tokens: 최대 토큰 수
            
        Returns:
            LLM 응답
        """
        try:
            if self.llm_type == "local":
                return await self._generate_local_response(query, context, max_tokens)
            else:
                return await self._generate_api_response(query, context, max_tokens)
                
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return "죄송합니다. 응답을 생성할 수 없습니다."
    
    async def _generate_local_response(
        self,
        query: str,
        context: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """로컬 LLM 응답 생성"""
        try:
            model = self.llm["model"]
            tokenizer = self.llm["tokenizer"]
            
            # 프롬프트 구성
            if context:
                prompt = f"""다음 컨텍스트를 참고하여 질문에 답변해주세요:

컨텍스트:
{context}

질문: {query}

답변:"""
            else:
                prompt = f"질문: {query}\n답변:"
            
            # 토큰화
            inputs = tokenizer(prompt, return_tensors="pt")
            if self.llm["device"] != "cpu":
                inputs = {k: v.to(self.llm["device"]) for k, v in inputs.items()}
            
            # 생성
            max_length = max_tokens or settings.LOCAL_LLM_MAX_LENGTH
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_length=max_length,
                    temperature=settings.LOCAL_LLM_TEMPERATURE,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id
                )
            
            # 디코딩
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # 프롬프트 제거
            response = response.replace(prompt, "").strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Local response generation failed: {e}")
            raise
    
    async def _generate_api_response(
        self,
        query: str,
        context: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """API LLM 응답 생성"""
        try:
            if self.api_type == "gemini":
                return await self._generate_gemini_response(query, context, max_tokens)
            elif self.api_type == "openai":
                return await self._generate_openai_response(query, context, max_tokens)
            elif self.api_type == "anthropic":
                return await self._generate_anthropic_response(query, context, max_tokens)
            else:
                raise ValueError(f"Unknown API type: {self.api_type}")
                
        except Exception as e:
            logger.error(f"API response generation failed: {e}")
            raise
    
    async def _generate_openai_response(
        self,
        query: str,
        context: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """OpenAI API 응답 생성"""
        try:
            # 프롬프트 구성
            if context:
                system_prompt = f"""다음 컨텍스트를 참고하여 질문에 답변해주세요:

컨텍스트:
{context}"""
                user_prompt = query
            else:
                system_prompt = "당신은 도움이 되는 AI 어시스턴트입니다."
                user_prompt = query
            
            # API 호출
            response = self.llm.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=max_tokens or settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"OpenAI response generation failed: {e}")
            raise
    
    async def _generate_anthropic_response(
        self,
        query: str,
        context: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Anthropic API 응답 생성"""
        try:
            # 프롬프트 구성
            if context:
                prompt = f"""다음 컨텍스트를 참고하여 질문에 답변해주세요:

컨텍스트:
{context}

질문: {query}"""
            else:
                prompt = query
            
            # API 호출
            response = self.llm.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=max_tokens or 4096,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Anthropic response generation failed: {e}")
            raise
    
    async def _generate_gemini_response(
        self,
        query: str,
        context: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Google Gemini API 응답 생성"""
        try:
            # 프롬프트 구성
            if context:
                prompt = f"""다음 컨텍스트를 참고하여 질문에 답변해주세요:

컨텍스트:
{context}

질문: {query}

답변:"""
            else:
                prompt = f"질문: {query}\n답변:"
            
            # API 호출
            response = self.llm.generate_content(
                prompt,
                generation_config={
                    "max_output_tokens": max_tokens or settings.GEMINI_MAX_TOKENS,
                    "temperature": settings.GEMINI_TEMPERATURE,
                }
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Gemini response generation failed: {e}")
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """모델 정보 조회"""
        if self.llm_type == "local":
            return {
                "type": self.llm_type,
                "model": "Qwen 2.5 32B",
                "device": settings.LOCAL_LLM_DEVICE
            }
        else:
            model_name = {
                "gemini": settings.GEMINI_MODEL,
                "openai": settings.OPENAI_MODEL,
                "anthropic": settings.ANTHROPIC_MODEL
            }.get(self.api_type, "Unknown")
            
            return {
                "type": self.llm_type,
                "model": model_name,
                "device": "API"
            }


