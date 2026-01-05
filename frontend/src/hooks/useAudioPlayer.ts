import { useEffect, useRef, useState } from 'react';
import { usePlayerStore } from '../store/usePlayerStore';

export const useAudioPlayer = () => {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isReady, setIsReady] = useState(false);
  const { 
    currentChapter, 
    isPlaying, 
    volume, 
    playbackSpeed, 
    setPlaying, 
    setCurrentTime, 
    setDuration,
    playNext 
  } = usePlayerStore();

  // Inicializar elemento de áudio e listeners
  useEffect(() => {
    if (!audioRef.current) {
      audioRef.current = new Audio();
    }

    const audio = audioRef.current;

    const handleTimeUpdate = () => setCurrentTime(audio.currentTime);
    
    const handleLoadStart = () => {
      console.log('[AudioPlayer] loadstart - Carregamento iniciado');
      setIsLoading(true);
      setIsReady(false);
    };
    
    const handleLoadedMetadata = () => {
      console.log('[AudioPlayer] loadedmetadata - Metadados carregados, duration:', audio.duration, 'readyState:', audio.readyState);
      setDuration(audio.duration);
      setIsLoading(false);
      // Se já temos metadados suficientes, considerar pronto
      if (audio.readyState >= HTMLMediaElement.HAVE_METADATA) {
        setIsReady(true);
      }
    };
    
    const handleWaiting = () => {
      console.log('[AudioPlayer] waiting - Aguardando dados');
      setIsLoading(true);
    };
    
    const handlePlaying = () => {
      console.log('[AudioPlayer] playing - Reproduzindo');
      setIsLoading(false);
      setIsReady(true);
    };
    
    const handleCanPlay = () => {
      console.log('[AudioPlayer] canplay - Pode reproduzir, readyState:', audio.readyState);
      setIsLoading(false);
      setIsReady(true);
    };
    
    const handleCanPlayThrough = () => {
      console.log('[AudioPlayer] canplaythrough - Pode reproduzir até o fim, readyState:', audio.readyState);
      setIsLoading(false);
      setIsReady(true);
    };
    
    const handleLoadedData = () => {
      console.log('[AudioPlayer] loadeddata - Dados carregados, readyState:', audio.readyState);
      setIsReady(true);
    };
    
    const handleEnded = () => {
      console.log('[AudioPlayer] ended - Áudio terminou');
      setPlaying(false);
      setIsReady(false);
      playNext();
    };
    
    const handleError = (e: any) => {
      console.error('[AudioPlayer] error:', e);
      setIsLoading(false);
      setIsReady(false);
      setPlaying(false);
      
      const error = audio.error;
      if (error) {
        switch (error.code) {
          case MediaError.MEDIA_ERR_SRC_NOT_SUPPORTED:
            console.error("Erro ao reproduzir áudio: NotSupportedError: The element has no supported sources.");
            console.error("URL do áudio:", audio.src);
            console.error("Verifique se a URL está válida e acessível.");
            break;
          case MediaError.MEDIA_ERR_ABORTED:
            console.warn("Carregamento do áudio foi abortado.");
            break;
          case MediaError.MEDIA_ERR_NETWORK:
            console.error("Erro de rede ao carregar o áudio.");
            break;
          case MediaError.MEDIA_ERR_DECODE:
            console.error("Erro ao decodificar o áudio.");
            break;
          default:
            console.error("Erro desconhecido ao reproduzir áudio:", error);
        }
      }
    };

    audio.addEventListener('timeupdate', handleTimeUpdate);
    audio.addEventListener('loadstart', handleLoadStart);
    audio.addEventListener('loadedmetadata', handleLoadedMetadata);
    audio.addEventListener('waiting', handleWaiting);
    audio.addEventListener('playing', handlePlaying);
    audio.addEventListener('canplay', handleCanPlay);
    audio.addEventListener('canplaythrough', handleCanPlayThrough);
    audio.addEventListener('loadeddata', handleLoadedData);
    audio.addEventListener('ended', handleEnded);
    audio.addEventListener('error', handleError);

    return () => {
      audio.removeEventListener('timeupdate', handleTimeUpdate);
      audio.removeEventListener('loadstart', handleLoadStart);
      audio.removeEventListener('loadedmetadata', handleLoadedMetadata);
      audio.removeEventListener('waiting', handleWaiting);
      audio.removeEventListener('playing', handlePlaying);
      audio.removeEventListener('canplay', handleCanPlay);
      audio.removeEventListener('canplaythrough', handleCanPlayThrough);
      audio.removeEventListener('loadeddata', handleLoadedData);
      audio.removeEventListener('ended', handleEnded);
      audio.removeEventListener('error', handleError);
      
      // Limpar blob URL ao desmontar
      if (audio.dataset.blobUrl) {
        URL.revokeObjectURL(audio.dataset.blobUrl);
        delete audio.dataset.blobUrl;
      }
    };
  }, [setCurrentTime, setDuration, setPlaying, playNext]);

  // Sincronizar fonte do áudio quando o capítulo ou URL mudar
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    // Se não há capítulo ou URL, limpar e resetar
    if (!currentChapter?.signed_audio_url) {
      console.log('[AudioPlayer] Sem capítulo ou URL, limpando áudio');
      setIsReady(false);
      setIsLoading(false);
      audio.pause();
      audio.src = '';
      // Limpar blob URL anterior se existir
      if (audio.dataset.blobUrl) {
        URL.revokeObjectURL(audio.dataset.blobUrl);
        delete audio.dataset.blobUrl;
      }
      return;
    }

    // Validar URL antes de definir
    const audioUrl = currentChapter.signed_audio_url.trim();
    if (!audioUrl || audioUrl === '') {
      console.error("[AudioPlayer] URL do áudio está vazia ou inválida");
      setIsReady(false);
      setIsLoading(false);
      setPlaying(false);
      audio.pause();
      audio.src = '';
      return;
    }

    // Normalizar URLs para comparação (remove query params e fragmentos para comparação básica)
    const normalizeUrl = (url: string) => {
      try {
        const urlObj = new URL(url);
        return urlObj.origin + urlObj.pathname;
      } catch {
        return url;
      }
    };

    const currentSrcNormalized = audio.src ? normalizeUrl(audio.src) : '';
    const newUrlNormalized = normalizeUrl(audioUrl);

    // Se o capítulo mudou OU a URL mudou, carregar novo áudio
    // Usar currentChapter?.id como trigger principal para garantir reset quando capítulo muda
    const chapterChanged = audio.dataset.chapterId !== currentChapter.id;
    const urlChanged = currentSrcNormalized !== newUrlNormalized;

    if (chapterChanged || urlChanged) {
      console.log('[AudioPlayer] Carregando novo áudio:', {
        chapterId: currentChapter.id,
        chapterChanged,
        urlChanged,
        oldSrc: audio.src,
        newUrl: audioUrl
      });
      
      setIsLoading(true);
      setIsReady(false);
      
      // Pausar antes de mudar a fonte
      audio.pause();
      
      // Armazenar ID do capítulo no dataset para comparação futura
      audio.dataset.chapterId = currentChapter.id;
      
      // Carregar áudio SEM cookies usando fetch + blob URL
      const loadAudioWithoutCookies = async () => {
        try {
          console.log('[AudioPlayer] Baixando áudio sem cookies...');
          
          // Fetch sem credenciais/cookies - CRÍTICO para não invalidar assinatura AWS4
          const response = await fetch(audioUrl, { credentials: 'omit' });
          
          if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
          }
          
          // Criar blob URL local
          const blob = await response.blob();
          const blobUrl = URL.createObjectURL(blob);
          
          console.log('[AudioPlayer] Blob URL criada:', blobUrl.substring(0, 50) + '...');
          
          // Limpar blob anterior se existir
          if (audio.dataset.blobUrl) {
            URL.revokeObjectURL(audio.dataset.blobUrl);
          }
          
          // Armazenar referência do blob URL para cleanup posterior
          audio.dataset.blobUrl = blobUrl;
          audio.src = blobUrl;
          audio.load();
          
          console.log('[AudioPlayer] Áudio carregado com sucesso sem cookies');
        } catch (error) {
          console.error('[AudioPlayer] Erro ao carregar áudio sem cookies:', error);
          setIsReady(false);
          setIsLoading(false);
          setPlaying(false);
        }
      };
      
      loadAudioWithoutCookies();
    } else {
      console.log('[AudioPlayer] URL não mudou, mantendo áudio atual');
    }
  }, [currentChapter?.id, currentChapter?.signed_audio_url, setPlaying]);

  // Sincronizar estado de reprodução
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio || !audio.src) {
      console.log('[AudioPlayer] Sem áudio ou src, não fazendo nada');
      return;
    }

    console.log('[AudioPlayer] Sincronizando reprodução:', {
      isPlaying,
      isReady,
      readyState: audio.readyState,
      src: audio.src.substring(0, 50) + '...'
    });

    const handlePlayError = (err: any) => {
      if (err.name === 'NotAllowedError') {
        console.warn("[AudioPlayer] Autoplay bloqueado pelo navegador. O usuário precisa interagir primeiro.");
        setPlaying(false);
      } else if (err.name === 'AbortError') {
        // Reprodução interrompida por uma nova carga, ignorar
        console.log('[AudioPlayer] Reprodução abortada (nova carga)');
      } else if (err.name === 'NotSupportedError') {
        console.error("[AudioPlayer] Erro ao reproduzir áudio: NotSupportedError - O formato de áudio não é suportado ou a URL está inválida.");
        console.error("URL:", audio.src);
        setPlaying(false);
        setIsReady(false);
      } else {
        console.error("[AudioPlayer] Erro ao reproduzir áudio:", err);
        setPlaying(false);
      }
    };

    const attemptPlay = async () => {
      try {
        // Verificar readyState diretamente
        const canPlayNow = audio.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA;
        
        if (canPlayNow) {
          console.log('[AudioPlayer] Tentando reproduzir agora (readyState:', audio.readyState, ')');
          await audio.play();
          console.log('[AudioPlayer] Reprodução iniciada com sucesso');
        } else {
          console.log('[AudioPlayer] Aguardando áudio ficar pronto (readyState:', audio.readyState, ')');
          // Aguardar evento canplay ou canplaythrough
          const waitForReady = () => {
            if (audio.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) {
              console.log('[AudioPlayer] Áudio pronto, tentando reproduzir');
              audio.play().catch(handlePlayError);
            } else {
              // Tentar novamente quando canplay ou canplaythrough dispararem
              audio.addEventListener('canplay', waitForReady, { once: true });
              audio.addEventListener('canplaythrough', waitForReady, { once: true });
            }
          };
          waitForReady();
        }
      } catch (err: any) {
        handlePlayError(err);
      }
    };

    if (isPlaying) {
      // Se está pronto ou pode ficar pronto, tentar reproduzir
      if (isReady || audio.readyState >= HTMLMediaElement.HAVE_METADATA) {
        attemptPlay();
      } else {
        // Aguardar até estar pronto
        console.log('[AudioPlayer] isPlaying=true mas não está pronto, aguardando eventos');
        const waitForReady = () => {
          console.log('[AudioPlayer] Evento de prontidão disparado, tentando reproduzir');
          attemptPlay();
        };
        audio.addEventListener('canplay', waitForReady, { once: true });
        audio.addEventListener('canplaythrough', waitForReady, { once: true });
        audio.addEventListener('loadeddata', waitForReady, { once: true });
      }
    } else {
      // Pausar se não está tocando
      if (!audio.paused) {
        console.log('[AudioPlayer] Pausando áudio');
        audio.pause();
      }
    }
  }, [isPlaying, isReady, currentChapter?.id, setPlaying]);

  // Sincronizar volume
  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.volume = volume;
    }
  }, [volume]);

  // Sincronizar velocidade de reprodução
  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.playbackRate = playbackSpeed;
    }
  }, [playbackSpeed]);

  const seek = (time: number) => {
    const audio = audioRef.current;
    if (audio && audio.src) {
      // Permitir seek se tiver metadados carregados (readyState >= HAVE_METADATA)
      if (audio.readyState >= HTMLMediaElement.HAVE_METADATA) {
        audio.currentTime = time;
        setCurrentTime(time);
      } else {
        console.log('[AudioPlayer] Seek ignorado - áudio não está pronto (readyState:', audio.readyState, ')');
      }
    }
  };

  return { seek, isLoading };
};

