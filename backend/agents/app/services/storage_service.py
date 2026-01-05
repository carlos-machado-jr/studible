"""
Serviço de storage para upload/download assíncrono com MinIO
"""
import io
import asyncio
from typing import Optional
from minio import Minio
from minio.error import S3Error
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class StorageService:
    """Serviço de storage assíncrono para MinIO"""
    
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_USE_SSL,
            region=""  # Usar região vazia para MinIO local
        )
        self.bucket_pdfs = settings.MINIO_BUCKET_PDFS
        self.bucket_audios = settings.MINIO_BUCKET_AUDIOS
        self._ensure_buckets()
    
    def _ensure_buckets(self):
        """Garante que os buckets existem (síncrono, chamado no init)"""
        try:
            if not self.client.bucket_exists(self.bucket_pdfs):
                self.client.make_bucket(self.bucket_pdfs)
            if not self.client.bucket_exists(self.bucket_audios):
                self.client.make_bucket(self.bucket_audios)
        except S3Error as e:
            logger.error(f"Error ensuring buckets exist: {e}")
            # Não levantar exceção aqui para não quebrar o init
    
    async def upload_audio_async(
        self,
        audio_bytes: bytes,
        object_name: str
    ) -> str:
        """
        Upload assíncrono de áudio para MinIO
        
        Args:
            audio_bytes: Conteúdo do áudio em bytes
            object_name: Nome do objeto no storage (ex: "books/{book_id}/{chapter_id}.mp3")
            
        Returns:
            str: Caminho do objeto no storage
        """
        try:
            # Executar upload em thread pool para não bloquear
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                self._upload_audio_sync,
                audio_bytes,
                object_name
            )
            
            logger.info(f"Audio uploaded: {object_name}")
            return object_name
            
        except Exception as e:
            logger.error(f"Error uploading audio: {e}")
            raise ValueError(f"Failed to upload audio: {str(e)}")
    
    def _upload_audio_sync(self, audio_bytes: bytes, object_name: str):
        """Upload síncrono de áudio (executado em thread pool)"""
        file_stream = io.BytesIO(audio_bytes)
        file_size = len(audio_bytes)
        
        # Determinar content_type baseado na extensão do arquivo
        object_name_lower = object_name.lower()
        if object_name_lower.endswith(".mp3"):
            content_type = "audio/mpeg"
        elif object_name_lower.endswith(".wav"):
            content_type = "audio/wav"
        elif object_name_lower.endswith(".ogg"):
            content_type = "audio/ogg"
        elif object_name_lower.endswith(".m4a"):
            content_type = "audio/mp4"
        elif object_name_lower.endswith(".flac"):
            content_type = "audio/flac"
        else:
            # Default para MP3 se não reconhecer
            content_type = "audio/mpeg"
            logger.warning(f"Unknown audio extension for {object_name}, using audio/mpeg")
        
        logger.debug(f"Uploading audio: {object_name} ({file_size} bytes, content_type: {content_type})")
        
        self.client.put_object(
            self.bucket_audios,
            object_name,
            file_stream,
            file_size,
            content_type=content_type
        )
    
    async def download_file_async(
        self,
        bucket: str,
        object_name: str
    ) -> bytes:
        """
        Download assíncrono de arquivo do storage
        
        Args:
            bucket: Nome do bucket
            object_name: Nome do objeto
            
        Returns:
            bytes: Conteúdo do arquivo
        """
        try:
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(
                None,
                self._download_file_sync,
                bucket,
                object_name
            )
            return data
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            raise ValueError(f"Failed to download file: {str(e)}")
    
    def _download_file_sync(self, bucket: str, object_name: str) -> bytes:
        """Download síncrono (executado em thread pool)"""
        response = self.client.get_object(bucket, object_name)
        data = response.read()
        response.close()
        response.release_conn()
        return data

