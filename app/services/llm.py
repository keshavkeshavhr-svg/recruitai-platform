"""
LLM client abstraction supporting OpenAI and Groq.
Provides unified interface for LLM operations with retry logic and validation.
"""

import json
import logging
from typing import Optional, Dict, Any, Type
from abc import ABC, abstractmethod
from pydantic import BaseModel, ValidationError

from openai import OpenAI
from groq import Groq

from app.config import Settings

logger = logging.getLogger(__name__)


class LLMClient(ABC):
    """Abstract LLM client interface"""
    
    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        json_mode: bool = False
    ) -> str:
        """Generate text from LLM"""
        pass
    
    @abstractmethod
    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[BaseModel],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> BaseModel:
        """Generate structured output validated by Pydantic model"""
        pass


class OpenAIClient(LLMClient):
    """OpenAI client implementation"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        kwargs = {"api_key": settings.OPENAI_API_KEY}
        
        # Support custom API base (for Nara Router or other OpenAI-compatible endpoints)
        if hasattr(settings, 'OPENAI_API_BASE') and settings.OPENAI_API_BASE:
            kwargs["base_url"] = settings.OPENAI_API_BASE
        
        self.client = OpenAI(**kwargs)
        self.model = settings.OPENAI_MODEL
        self.default_temperature = settings.OPENAI_TEMPERATURE
        self.default_max_tokens = settings.OPENAI_MAX_TOKENS
        
        api_base = getattr(settings, 'OPENAI_API_BASE', 'api.openai.com')
        logger.info(f"Initialized OpenAI client with model: {self.model}, base_url: {api_base}")
    
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        json_mode: bool = False
    ) -> str:
        """Generate text from OpenAI"""
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature or self.default_temperature,
                "max_tokens": max_tokens or self.default_max_tokens,
            }
            
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[BaseModel],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> BaseModel:
        """Generate structured output using JSON mode"""
        # Add JSON instruction to system prompt
        enhanced_system = f"""{system_prompt}

CRITICAL: You must respond with valid JSON matching this exact schema:
{response_model.model_json_schema()}

Return ONLY the JSON object, no additional text."""
        
        response_text = self.generate(
            system_prompt=enhanced_system,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=True
        )
        
        # Parse and validate
        try:
            data = json.loads(response_text)
            return response_model(**data)
        except (json.JSONDecodeError, ValidationError) as e:
            logger.error(f"Failed to parse structured response: {e}")
            logger.error(f"Response text: {response_text}")
            raise ValueError(f"Invalid structured response from LLM: {e}")


class GroqClient(LLMClient):
    """Groq client implementation"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL
        self.default_temperature = settings.GROQ_TEMPERATURE
        self.default_max_tokens = settings.GROQ_MAX_TOKENS
        
        logger.info(f"Initialized Groq client with model: {self.model}")
    
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        json_mode: bool = False
    ) -> str:
        """Generate text from Groq"""
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature or self.default_temperature,
                "max_tokens": max_tokens or self.default_max_tokens,
            }
            
            # Groq supports JSON mode
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise
    
    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[BaseModel],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> BaseModel:
        """Generate structured output using JSON mode"""
        # Get schema fields for clearer instructions
        schema = response_model.model_json_schema()
        required_fields = schema.get('required', [])
        properties = schema.get('properties', {})
        
        # Build a clearer field description
        field_descriptions = []
        for field_name, field_info in properties.items():
            field_type = field_info.get('type', 'any')
            field_desc = field_info.get('description', '')
            is_required = field_name in required_fields
            req_marker = " (REQUIRED)" if is_required else " (optional)"
            field_descriptions.append(f'  - "{field_name}": {field_type}{req_marker} - {field_desc}')
        
        fields_text = "\n".join(field_descriptions)
        
        # Add JSON instruction to system prompt
        enhanced_system = f"""{system_prompt}

CRITICAL: You must respond with valid JSON containing these fields:
{fields_text}

Return ONLY a JSON object with the actual data extracted from the input, NOT the schema definition.
Do NOT return property definitions - return actual values.
Example format: {{"field1": "actual value", "field2": ["item1", "item2"], ...}}"""
        
        response_text = self.generate(
            system_prompt=enhanced_system,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=True
        )
        
        # Parse and validate
        try:
            data = json.loads(response_text)
            return response_model(**data)
        except (json.JSONDecodeError, ValidationError) as e:
            logger.error(f"Failed to parse structured response: {e}")
            logger.error(f"Response text: {response_text}")
            raise ValueError(f"Invalid structured response from LLM: {e}")


class LLMService:
    """
    LLM service with retry logic, fallback, and error handling.
    Provides high-level interface for LLM operations.
    """
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = self._create_client()
        self.max_retries = settings.LLM_RETRY_ATTEMPTS
        
    def _create_client(self) -> LLMClient:
        """Create appropriate LLM client based on configuration"""
        if self.settings.LLM_PROVIDER == "openai":
            return OpenAIClient(self.settings)
        elif self.settings.LLM_PROVIDER == "groq":
            return GroqClient(self.settings)
        else:
            raise ValueError(f"Unknown LLM provider: {self.settings.LLM_PROVIDER}")
    
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        json_mode: bool = False
    ) -> str:
        """Generate text with retry logic"""
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                return self.client.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    json_mode=json_mode
                )
            except Exception as e:
                last_error = e
                logger.warning(f"LLM generation attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries - 1:
                    continue
        
        # All retries failed
        logger.error(f"All {self.max_retries} LLM generation attempts failed")
        raise last_error
    
    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[BaseModel],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        fallback_value: Optional[BaseModel] = None
    ) -> BaseModel:
        """
        Generate structured output with retry and optional fallback.
        
        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            response_model: Pydantic model for validation
            temperature: Temperature override
            max_tokens: Max tokens override
            fallback_value: Fallback value if all retries fail
        
        Returns:
            Validated Pydantic model instance
        
        Raises:
            ValueError: If generation fails and no fallback provided
        """
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                return self.client.generate_structured(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    response_model=response_model,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
            except Exception as e:
                last_error = e
                logger.warning(f"Structured generation attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries - 1:
                    continue
        
        # All retries failed
        logger.error(f"All {self.max_retries} structured generation attempts failed")
        
        if fallback_value is not None:
            logger.warning(f"Using fallback value for {response_model.__name__}")
            return fallback_value
        
        raise ValueError(f"Failed to generate structured output: {last_error}")
    
    def generate_with_validation(
        self,
        system_prompt: str,
        user_prompt: str,
        validation_fn: callable,
        max_attempts: Optional[int] = None
    ) -> str:
        """
        Generate text with custom validation function.
        Retries if validation fails.
        
        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            validation_fn: Function that takes response text and returns (is_valid, error_message)
            max_attempts: Max validation attempts (defaults to LLM_RETRY_ATTEMPTS)
        
        Returns:
            Validated response text
        """
        max_attempts = max_attempts or self.max_retries
        
        for attempt in range(max_attempts):
            try:
                response = self.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt
                )
                
                is_valid, error_msg = validation_fn(response)
                
                if is_valid:
                    return response
                
                logger.warning(f"Validation failed (attempt {attempt + 1}): {error_msg}")
                
                # Enhance prompt with validation feedback
                user_prompt += f"\n\nPrevious attempt failed validation: {error_msg}. Please correct and try again."
                
            except Exception as e:
                logger.warning(f"Generation attempt {attempt + 1} failed: {e}")
        
        raise ValueError(f"Failed to generate valid response after {max_attempts} attempts")


# Global LLM service instance (initialized in main.py)
_llm_service: Optional[LLMService] = None


def init_llm_service(settings: Settings) -> LLMService:
    """Initialize global LLM service"""
    global _llm_service
    _llm_service = LLMService(settings)
    return _llm_service


def get_llm_service() -> LLMService:
    """Get global LLM service instance"""
    if _llm_service is None:
        raise RuntimeError("LLM service not initialized. Call init_llm_service first.")
    return _llm_service
