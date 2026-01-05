import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { PlayerState, Book, Chapter } from '../types';

export const usePlayerStore = create<PlayerState>()(
  persist(
    (set, get) => ({
      currentBook: null,
      currentChapter: null,
      isPlaying: false,
      volume: 0.7,
      playbackSpeed: 1.0,
      currentTime: 0,
      duration: 0,
      queue: [],

      setBook: (book: Book) => set({ currentBook: book }),
      
      setChapter: (chapter: Chapter) => set({ 
        currentChapter: chapter,
        currentTime: 0,
        isPlaying: true 
      }),

      updateCurrentChapter: (chapter: Partial<Chapter>) => set((state) => ({
        currentChapter: state.currentChapter ? { ...state.currentChapter, ...chapter } : null
      })),

      setPlaying: (isPlaying: boolean) => set({ isPlaying }),

      setVolume: (volume: number) => set({ volume }),

      setPlaybackSpeed: (playbackSpeed: number) => set({ playbackSpeed }),

      setCurrentTime: (currentTime: number) => set({ currentTime }),

      setDuration: (duration: number) => set({ duration }),

      setQueue: (queue: Chapter[]) => set({ queue }),

      playNext: () => {
        const { queue, currentChapter } = get();
        if (!currentChapter || queue.length === 0) return;

        const currentIndex = queue.findIndex((ch) => ch.id === currentChapter.id);
        if (currentIndex < queue.length - 1) {
          set({ 
            currentChapter: queue[currentIndex + 1],
            currentTime: 0,
            isPlaying: true 
          });
        }
      },

      playPrevious: () => {
        const { queue, currentChapter, currentTime } = get();
        
        // Se estiver nos primeiros 3 segundos, volta para o anterior, senão reinicia o atual
        if (currentTime > 3) {
          set({ currentTime: 0 });
          return;
        }

        if (!currentChapter || queue.length === 0) return;

        const currentIndex = queue.findIndex((ch) => ch.id === currentChapter.id);
        if (currentIndex > 0) {
          set({ 
            currentChapter: queue[currentIndex - 1],
            currentTime: 0,
            isPlaying: true 
          });
        }
      },
    }),
    {
      name: 'studible-player-storage',
      partialize: (state) => ({
        volume: state.volume,
        playbackSpeed: state.playbackSpeed,
        currentBook: state.currentBook,
        // Não persistimos a URL assinada porque ela expira
        currentChapter: state.currentChapter ? { 
          ...state.currentChapter, 
          signed_audio_url: undefined 
        } : null,
        queue: state.queue.map(ch => ({ ...ch, signed_audio_url: undefined })),
      }),
    }
  )
);

