"""
Serviço para conversão de áudio PCM para MP3 usando ffmpeg diretamente
"""
import io
import wave
import logging
import subprocess
import tempfile
import os
from typing import Tuple

logger = logging.getLogger(__name__)


class AudioConverter:
    """Converte áudio PCM raw para MP3 usando ffmpeg"""
    
    def __init__(self):
        # Parâmetros padrão do Gemini TTS
        self.sample_rate = 24000  # Hz
        self.channels = 1  # Mono
        self.sample_width = 2  # 16-bit (2 bytes)
        self.mp3_bitrate = "128k"  # Bitrate para MP3
    
    def _check_ffmpeg(self) -> bool:
        """Verifica se ffmpeg está disponível"""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
            return False
    
    def pcm_to_wav(self, pcm_data: bytes) -> bytes:
        """
        Converte PCM raw para WAV
        
        Args:
            pcm_data: Dados PCM raw em bytes
            
        Returns:
            bytes: Dados WAV em bytes
        """
        try:
            # Criar arquivo WAV em memória
            wav_buffer = io.BytesIO()
            
            with wave.open(wav_buffer, "wb") as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.sample_width)
                wf.setframerate(self.sample_rate)
                wf.writeframes(pcm_data)
            
            wav_buffer.seek(0)
            wav_bytes = wav_buffer.read()
            
            logger.debug(f"Converted PCM to WAV: {len(pcm_data)} bytes -> {len(wav_bytes)} bytes")
            return wav_bytes
            
        except Exception as e:
            logger.error(f"Error converting PCM to WAV: {e}")
            raise ValueError(f"Failed to convert PCM to WAV: {str(e)}")
    
    def wav_to_mp3(self, wav_data: bytes, bitrate: str = None) -> Tuple[bytes, float]:
        """
        Converte WAV para MP3 e calcula duração usando ffmpeg
        
        Args:
            wav_data: Dados WAV em bytes
            bitrate: Bitrate para MP3 (default: self.mp3_bitrate)
            
        Returns:
            Tuple[bytes, float]: (dados MP3 em bytes, duração em minutos)
        """
        if not self._check_ffmpeg():
            raise RuntimeError("ffmpeg não está instalado ou não está no PATH")
        
        bitrate = bitrate or self.mp3_bitrate
        
        # Usar arquivos temporários para conversão
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as wav_file:
            wav_file.write(wav_data)
            wav_path = wav_file.name
        
        try:
            mp3_path = wav_path.replace(".wav", ".mp3")
            
            # Converter WAV para MP3 usando ffmpeg
            cmd = [
                "ffmpeg",
                "-i", wav_path,
                "-codec:a", "libmp3lame",
                "-b:a", bitrate,
                "-y",  # Sobrescrever arquivo de saída se existir
                mp3_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                logger.error(f"ffmpeg error: {result.stderr}")
                raise ValueError(f"ffmpeg falhou ao converter WAV para MP3: {result.stderr}")
            
            # Ler arquivo MP3 gerado
            with open(mp3_path, "rb") as mp3_file:
                mp3_bytes = mp3_file.read()
            
            # Calcular duração usando ffprobe
            duration_seconds = self._get_audio_duration(wav_path)
            duration_minutes = duration_seconds / 60.0
            
            logger.debug(f"Converted WAV to MP3: {len(wav_data)} bytes -> {len(mp3_bytes)} bytes, duration: {duration_minutes:.2f} min")
            
            return mp3_bytes, duration_minutes
            
        finally:
            # Limpar arquivos temporários
            try:
                if os.path.exists(wav_path):
                    os.unlink(wav_path)
                if os.path.exists(mp3_path):
                    os.unlink(mp3_path)
            except Exception as e:
                logger.warning(f"Erro ao limpar arquivos temporários: {e}")
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """
        Obtém a duração do áudio em segundos usando ffprobe
        
        Args:
            audio_path: Caminho do arquivo de áudio
            
        Returns:
            float: Duração em segundos
        """
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                duration = float(result.stdout.strip())
                return duration
            else:
                # Fallback: calcular duração baseado no tamanho do arquivo
                logger.warning(f"ffprobe falhou, calculando duração manualmente: {result.stderr}")
                return self._calculate_duration_from_size(audio_path)
                
        except Exception as e:
            logger.warning(f"Erro ao obter duração com ffprobe: {e}, calculando manualmente")
            return self._calculate_duration_from_size(audio_path)
    
    def _calculate_duration_from_size(self, audio_path: str) -> float:
        """
        Calcula duração baseado no tamanho do arquivo WAV
        
        Args:
            audio_path: Caminho do arquivo WAV
            
        Returns:
            float: Duração estimada em segundos
        """
        try:
            file_size = os.path.getsize(audio_path)
            # WAV tem header de ~44 bytes, então subtraímos isso
            audio_data_size = file_size - 44
            # Duração = tamanho dos dados / (sample_rate * channels * sample_width)
            duration = audio_data_size / (self.sample_rate * self.channels * self.sample_width)
            return duration
        except Exception as e:
            logger.error(f"Erro ao calcular duração: {e}")
            return 0.0
    
    def pcm_to_mp3(self, pcm_data: bytes, bitrate: str = None) -> Tuple[bytes, float]:
        """
        Pipeline completo: PCM → WAV → MP3
        
        Args:
            pcm_data: Dados PCM raw em bytes
            bitrate: Bitrate para MP3 (default: self.mp3_bitrate)
            
        Returns:
            Tuple[bytes, float]: (dados MP3 em bytes, duração em minutos)
        """
        try:
            logger.info(f"Converting PCM to MP3: {len(pcm_data)} bytes PCM")
            
            # Passo 1: PCM → WAV
            wav_data = self.pcm_to_wav(pcm_data)
            
            # Passo 2: WAV → MP3 (com cálculo de duração)
            mp3_data, duration_minutes = self.wav_to_mp3(wav_data, bitrate)
            
            logger.info(f"Successfully converted PCM to MP3: {len(mp3_data)} bytes, duration: {duration_minutes:.2f} minutes")
            
            return mp3_data, duration_minutes
            
        except Exception as e:
            logger.error(f"Error in PCM to MP3 conversion pipeline: {e}", exc_info=True)
            raise ValueError(f"Failed to convert PCM to MP3: {str(e)}")
