"""
Configuration management for SmartPrints services.

Provides centralized configuration using Pydantic settings with
environment variable support and validation.
"""

import os
from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    """Database configuration."""
    
    url: str = Field(default="postgresql+asyncpg://smartprints:password@localhost:5433/smartprints", description="Database connection URL")
    pool_size: int = Field(default=10, ge=1, le=50, description="Connection pool size")
    max_overflow: int = Field(default=20, ge=0, le=100, description="Max overflow connections")
    echo: bool = Field(default=False, description="Enable SQL query logging")
    
    class Config:
        env_prefix = "DATABASE_"


class RedisSettings(BaseSettings):
    """Redis configuration."""
    
    url: str = Field(default="redis://localhost:6380/0", description="Redis connection URL")
    db: int = Field(default=0, ge=0, le=15, description="Redis database number")
    max_connections: int = Field(default=20, ge=1, le=100, description="Max Redis connections")
    
    class Config:
        env_prefix = "REDIS_"


class LLMSettings(BaseSettings):
    """LLM provider configuration."""
    
    # OpenAI
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    openai_model: str = Field(default="gpt-4-turbo-preview", description="OpenAI model to use")
    openai_temperature: float = Field(default=0.1, ge=0, le=2, description="OpenAI temperature")
    openai_max_tokens: int = Field(default=4000, ge=100, le=8000, description="Max tokens for OpenAI")
    
    # Anthropic
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229", description="Anthropic model to use")
    anthropic_temperature: float = Field(default=0.1, ge=0, le=1, description="Anthropic temperature")
    anthropic_max_tokens: int = Field(default=4000, ge=100, le=8000, description="Max tokens for Anthropic")
    
    # Azure OpenAI
    azure_openai_endpoint: Optional[str] = Field(default=None, description="Azure OpenAI endpoint")
    azure_openai_api_key: Optional[str] = Field(default=None, description="Azure OpenAI API key")
    azure_openai_deployment: Optional[str] = Field(default=None, description="Azure OpenAI deployment name")
    
    # Rate limiting
    rate_limit_requests: int = Field(default=100, ge=1, description="Requests per window")
    rate_limit_window: int = Field(default=3600, ge=1, description="Rate limit window in seconds")
    
    class Config:
        env_prefix = "LLM_"


class StorageSettings(BaseSettings):
    """Storage configuration."""
    
    # S3/MinIO
    aws_access_key_id: Optional[str] = Field(default=None, description="AWS access key ID")
    aws_secret_access_key: Optional[str] = Field(default=None, description="AWS secret access key")
    s3_bucket: str = Field(default="smartprints-dev", description="S3 bucket name")
    s3_endpoint_url: Optional[str] = Field(default=None, description="S3 endpoint URL")
    
    # MinIO (for local development)
    minio_endpoint: Optional[str] = Field(default=None, description="MinIO endpoint")
    minio_access_key: Optional[str] = Field(default=None, description="MinIO access key")
    minio_secret_key: Optional[str] = Field(default=None, description="MinIO secret key")
    minio_bucket: str = Field(default="smartprints-dev", description="MinIO bucket name")
    minio_secure: bool = Field(default=True, description="Use HTTPS for MinIO")
    
    # Local storage
    local_storage_path: str = Field(default="./storage", description="Local storage path")
    
    class Config:
        env_prefix = "STORAGE_"


class TemporalSettings(BaseSettings):
    """Temporal workflow configuration."""
    
    host: str = Field(default="localhost:7233", description="Temporal server host")
    namespace: str = Field(default="default", description="Temporal namespace")
    task_queue: str = Field(default="smartprints", description="Default task queue")
    
    class Config:
        env_prefix = "TEMPORAL_"


class SecuritySettings(BaseSettings):
    """Security configuration."""
    
    secret_key: str = Field(default="your_secret_key_here_32_chars_min", description="Secret key for JWT tokens")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=30, ge=1, le=1440, description="Token expiration in minutes")
    
    # CORS
    allowed_origins: List[str] = Field(default=["http://localhost:3000"], description="Allowed CORS origins")
    allowed_methods: List[str] = Field(default=["GET", "POST", "PUT", "DELETE"], description="Allowed HTTP methods")
    allowed_headers: List[str] = Field(default=["*"], description="Allowed headers")
    
    class Config:
        env_prefix = "SECURITY_"


class MonitoringSettings(BaseSettings):
    """Monitoring and observability configuration."""
    
    # OpenTelemetry
    otel_exporter_otlp_endpoint: Optional[str] = Field(default=None, description="OTLP exporter endpoint")
    otel_service_name: str = Field(default="smartprints", description="OTEL service name")
    otel_service_version: str = Field(default="1.0.0", description="OTEL service version")
    
    # Prometheus
    prometheus_port: int = Field(default=8000, ge=1000, le=65535, description="Prometheus metrics port")
    
    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="Log format (json/text)")
    
    class Config:
        env_prefix = "MONITORING_"


class APISettings(BaseSettings):
    """API configuration."""
    
    v1_str: str = Field(default="/api/v1", description="API v1 path prefix")
    project_name: str = Field(default="SmartPrints", description="Project name")
    version: str = Field(default="1.0.0", description="API version")
    debug: bool = Field(default=True, description="Debug mode")
    
    # Rate limiting
    rate_limit_requests: int = Field(default=100, ge=1, description="API rate limit requests")
    rate_limit_window: int = Field(default=3600, ge=1, description="API rate limit window")
    
    class Config:
        env_prefix = "API_"


class FeatureFlags(BaseSettings):
    """Feature flags configuration."""
    
    enable_3d_preview: bool = Field(default=True, description="Enable 3D preview features")
    enable_real_time_collaboration: bool = Field(default=False, description="Enable real-time collaboration")
    enable_advanced_structural_analysis: bool = Field(default=False, description="Enable advanced structural analysis")
    enable_ai_optimization: bool = Field(default=True, description="Enable AI-powered optimization")
    
    class Config:
        env_prefix = "FEATURE_"


class Settings(BaseSettings):
    """Main application settings."""
    
    # Sub-configurations
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    storage: StorageSettings = Field(default_factory=StorageSettings)
    temporal: TemporalSettings = Field(default_factory=TemporalSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    monitoring: MonitoringSettings = Field(default_factory=MonitoringSettings)
    api: APISettings = Field(default_factory=APISettings)
    features: FeatureFlags = Field(default_factory=FeatureFlags)
    
    # Environment
    environment: str = Field(default="development", description="Environment name")
    
    @field_validator('environment')
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment setting."""
        allowed_envs = ["development", "staging", "production"]
        if v not in allowed_envs:
            raise ValueError(f"Environment must be one of: {allowed_envs}")
        return v
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
