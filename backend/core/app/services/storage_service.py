from minio import Minio
from minio.error import S3Error
from datetime import timedelta
from typing import Optional
import io
from app.core.config import settings
from app.exceptions import StorageError
import logging

logger = logging.getLogger(__name__)


class StorageService:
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
        """Garante que os buckets existem"""
        try:
            if not self.client.bucket_exists(self.bucket_pdfs):
                self.client.make_bucket(self.bucket_pdfs)
            if not self.client.bucket_exists(self.bucket_audios):
                self.client.make_bucket(self.bucket_audios)
        except S3Error as e:
            logger.error(f"Error ensuring buckets exist: {e}")
            raise StorageError(f"Failed to ensure buckets: {str(e)}")
    
    def upload_pdf(self, file_data: bytes, object_name: str) -> str:
        """
        Upload de PDF para MinIO
        Returns: caminho do objeto no storage
        """
        try:
            file_stream = io.BytesIO(file_data)
            file_size = len(file_data)
            
            self.client.put_object(
                self.bucket_pdfs,
                object_name,
                file_stream,
                file_size,
                content_type="application/pdf"
            )
            
            logger.info(f"PDF uploaded: {object_name}")
            return object_name
        except S3Error as e:
            logger.error(f"Error uploading PDF: {e}")
            raise StorageError(f"Failed to upload PDF: {str(e)}")
    
    def upload_audio(self, file_data: bytes, object_name: str) -> str:
        """
        Upload de áudio para MinIO
        Returns: caminho do objeto no storage
        """
        try:
            file_stream = io.BytesIO(file_data)
            file_size = len(file_data)
            
            self.client.put_object(
                self.bucket_audios,
                object_name,
                file_stream,
                file_size,
                content_type="audio/mpeg"
            )
            
            logger.info(f"Audio uploaded: {object_name}")
            return object_name
        except S3Error as e:
            logger.error(f"Error uploading audio: {e}")
            raise StorageError(f"Failed to upload audio: {str(e)}")
    
    def download_file(self, bucket: str, object_name: str) -> bytes:
        """Download de arquivo do storage"""
        try:
            response = self.client.get_object(bucket, object_name)
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as e:
            logger.error(f"Error downloading file: {e}")
            raise StorageError(f"Failed to download file: {str(e)}")
    
    def delete_file(self, bucket: str, object_name: str) -> None:
        """Deletar arquivo do storage"""
        try:
            self.client.remove_object(bucket, object_name)
            logger.info(f"File deleted: {object_name}")
        except S3Error as e:
            logger.error(f"Error deleting file: {e}")
            raise StorageError(f"Failed to delete file: {str(e)}")
    
    def generate_signed_url(
        self,
        bucket: str,
        object_name: str,
        expires_in_seconds: int = 3600
    ) -> str:
        """
        Gera URL assinada para acesso temporário ao arquivo
        Default: expira em 1 hora
        
        Args:
            bucket: Nome do bucket
            object_name: Nome do objeto no storage (deve ser path relativo, não URL completa)
            expires_in_seconds: Tempo de expiração em segundos
            
        Returns:
            str: URL assinada
            
        Raises:
            StorageError: Se objeto não existe ou há erro na geração
        """
        # Normalizar object_name primeiro
        normalized_object_name = self.normalize_object_name(object_name)
        
        logger.info(f"Generating signed URL for bucket={bucket}, object_name={normalized_object_name} (original: {object_name})")
        
        # Validar formato do object_name
        if not self.validate_object_name(normalized_object_name):
            error_msg = f"Invalid object name format: {object_name} (normalized: {normalized_object_name})"
            logger.error(error_msg)
            raise StorageError(error_msg)
        
        # Verificar se arquivo existe
        if not self.file_exists(bucket, normalized_object_name):
            error_msg = f"File does not exist in bucket: {bucket}/{normalized_object_name}"
            logger.error(error_msg)
            raise StorageError(error_msg)
        
        try:
            logger.debug(f"Calling presigned_get_object for {bucket}/{normalized_object_name}")
            url = self.client.presigned_get_object(
                bucket,
                normalized_object_name,
                expires=timedelta(seconds=expires_in_seconds)
            )
            logger.info(f"Signed URL generated successfully for {bucket}/{normalized_object_name}")
            logger.debug(f"Generated URL: {url[:100]}...")  # Log apenas início da URL por segurança
            return url
        except S3Error as e:
            error_msg = f"Error generating signed URL for {bucket}/{normalized_object_name}: {e}"
            logger.error(error_msg)
            raise StorageError(f"Failed to generate signed URL: {str(e)}")
        except Exception as e:
            error_msg = f"Unexpected error generating signed URL: {e}"
            logger.error(error_msg, exc_info=True)
            raise StorageError(f"Failed to generate signed URL: {str(e)}")
    
    def get_file_url(
        self,
        bucket: str,
        object_name: str,
        signed: bool = True,
        expires_in_seconds: int = 3600
    ) -> str:
        """
        Obter URL pública ou assinada do arquivo
        """
        if signed:
            return self.generate_signed_url(bucket, object_name, expires_in_seconds)
        else:
            # URL pública (se bucket for público)
            protocol = "https" if settings.MINIO_USE_SSL else "http"
            return f"{protocol}://{settings.MINIO_ENDPOINT}/{bucket}/{object_name}"
    
    def validate_file_type(self, filename: str, allowed_types: list[str]) -> bool:
        """Valida tipo de arquivo"""
        extension = filename.split('.')[-1].lower()
        return extension in allowed_types
    
    def validate_file_size(self, file_size: int, max_size_mb: int = 100) -> bool:
        """Valida tamanho do arquivo"""
        max_size_bytes = max_size_mb * 1024 * 1024
        return file_size <= max_size_bytes
    
    def file_exists(self, bucket: str, object_name: str) -> bool:
        """
        Verifica se arquivo existe no bucket
        
        Args:
            bucket: Nome do bucket
            object_name: Nome do objeto no storage
            
        Returns:
            bool: True se arquivo existe, False caso contrário
        """
        try:
            self.client.stat_object(bucket, object_name)
            return True
        except S3Error as e:
            if e.code == 'NoSuchKey':
                logger.debug(f"File does not exist: {bucket}/{object_name}")
                return False
            else:
                logger.warning(f"Error checking file existence: {e}")
                return False
        except Exception as e:
            logger.error(f"Unexpected error checking file existence: {e}")
            return False
    
    def validate_object_name(self, object_name: str) -> bool:
        """
        Valida formato do nome do objeto
        
        Args:
            object_name: Nome do objeto a validar
            
        Returns:
            bool: True se formato é válido, False caso contrário
        """
        if not object_name or not isinstance(object_name, str):
            return False
        
        # Não deve ser vazio ou apenas espaços
        if not object_name.strip():
            return False
        
        # Não deve começar ou terminar com /
        if object_name.startswith('/') or object_name.endswith('/'):
            return False
        
        # Não deve conter protocolo (http://, https://)
        if '://' in object_name:
            return False
        
        # Não deve conter caracteres inválidos para S3/MinIO
        # Caracteres válidos: letras, números, /, -, _, ., espaço
        # Mas vamos ser mais permissivos e apenas verificar o básico
        
        return True
    
    def normalize_object_name(self, object_name: str) -> str:
        """
        Normaliza o nome do objeto removendo caracteres problemáticos
        
        Args:
            object_name: Nome do objeto a normalizar
            
        Returns:
            str: Nome do objeto normalizado
        """
        if not object_name:
            return object_name
        
        # Remove espaços no início e fim
        normalized = object_name.strip()
        
        # Remove barras no início
        while normalized.startswith('/'):
            normalized = normalized[1:]
        
        # Se contém protocolo, tenta extrair apenas o path
        if '://' in normalized:
            parts = normalized.split('://', 1)
            if len(parts) > 1:
                path = parts[1]
                # Remove host/porta se presente
                if '/' in path:
                    path_parts = path.split('/', 1)
                    if len(path_parts) > 1:
                        normalized = path_parts[1]
                    else:
                        normalized = path_parts[0]
                else:
                    normalized = path
        
        # Remove nome do bucket se presente no início
        if normalized.startswith(f"{self.bucket_audios}/"):
            normalized = normalized[len(f"{self.bucket_audios}/"):]
        elif normalized.startswith(f"{self.bucket_pdfs}/"):
            normalized = normalized[len(f"{self.bucket_pdfs}/"):]
        
        return normalized

