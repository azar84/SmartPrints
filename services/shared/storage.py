"""
Storage management for SmartPrints services.

Provides file storage abstraction for S3, MinIO, and local storage.
"""

import os
from typing import Optional, BinaryIO, Dict, Any
from minio import Minio
from minio.error import S3Error
import boto3
from botocore.exceptions import ClientError

from .config import get_settings
from .logging import get_logger

logger = get_logger(__name__)


class StorageManager:
    """Storage manager for file operations."""
    
    def __init__(self, storage_config):
        """Initialize storage manager."""
        self.config = storage_config
        self.minio_client: Optional[Minio] = None
        self.s3_client: Optional[Any] = None
        self._connected = False
        
    async def connect(self) -> None:
        """Connect to storage service."""
        try:
            # Initialize MinIO client for local development
            if self.config.minio_endpoint:
                self.minio_client = Minio(
                    self.config.minio_endpoint,
                    access_key=self.config.minio_access_key,
                    secret_key=self.config.minio_secret_key,
                    secure=self.config.minio_secure
                )
                
                # Test connection
                self.minio_client.list_buckets()
                logger.info("MinIO connected successfully")
            
            # Initialize S3 client for production
            elif self.config.aws_access_key_id:
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=self.config.aws_access_key_id,
                    aws_secret_access_key=self.config.aws_secret_access_key,
                    endpoint_url=self.config.s3_endpoint_url
                )
                
                # Test connection
                self.s3_client.list_buckets()
                logger.info("S3 connected successfully")
            
            self._connected = True
            
        except Exception as e:
            logger.error(f"Storage connection failed: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Disconnect from storage service."""
        self._connected = False
        logger.info("Storage disconnected")
    
    async def upload_file(self, bucket: str, object_name: str, file_data: BinaryIO, content_type: str = "application/octet-stream") -> str:
        """Upload file to storage."""
        if not self._connected:
            raise RuntimeError("Storage not connected")
        
        try:
            if self.minio_client:
                # Upload to MinIO
                self.minio_client.put_object(
                    bucket, object_name, file_data, 
                    length=-1, part_size=10*1024*1024,
                    content_type=content_type
                )
                return f"minio://{bucket}/{object_name}"
            
            elif self.s3_client:
                # Upload to S3
                self.s3_client.upload_fileobj(
                    file_data, bucket, object_name,
                    ExtraArgs={'ContentType': content_type}
                )
                return f"s3://{bucket}/{object_name}"
            
            else:
                raise RuntimeError("No storage client available")
                
        except Exception as e:
            logger.error(f"File upload failed: {e}")
            raise
    
    async def download_file(self, bucket: str, object_name: str) -> bytes:
        """Download file from storage."""
        if not self._connected:
            raise RuntimeError("Storage not connected")
        
        try:
            if self.minio_client:
                # Download from MinIO
                response = self.minio_client.get_object(bucket, object_name)
                return response.read()
            
            elif self.s3_client:
                # Download from S3
                response = self.s3_client.get_object(Bucket=bucket, Key=object_name)
                return response['Body'].read()
            
            else:
                raise RuntimeError("No storage client available")
                
        except Exception as e:
            logger.error(f"File download failed: {e}")
            raise
    
    async def delete_file(self, bucket: str, object_name: str) -> None:
        """Delete file from storage."""
        if not self._connected:
            raise RuntimeError("Storage not connected")
        
        try:
            if self.minio_client:
                # Delete from MinIO
                self.minio_client.remove_object(bucket, object_name)
            
            elif self.s3_client:
                # Delete from S3
                self.s3_client.delete_object(Bucket=bucket, Key=object_name)
            
            else:
                raise RuntimeError("No storage client available")
                
        except Exception as e:
            logger.error(f"File deletion failed: {e}")
            raise
    
    async def health_check(self) -> bool:
        """Check storage health."""
        try:
            if self.minio_client:
                self.minio_client.list_buckets()
                return True
            elif self.s3_client:
                self.s3_client.list_buckets()
                return True
            else:
                return False
        except Exception as e:
            logger.error(f"Storage health check failed: {e}")
            return False


# Global storage manager instance
_storage_manager: Optional[StorageManager] = None


async def get_storage_manager() -> StorageManager:
    """Get storage manager instance."""
    global _storage_manager
    
    if not _storage_manager:
        settings = get_settings()
        _storage_manager = StorageManager(settings.storage)
        await _storage_manager.connect()
    
    return _storage_manager
