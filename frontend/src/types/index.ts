export interface Book {
  id: string;
  title: string;
  author: string;
  status: 'Pending' | 'In Progress' | 'Completed' | 'Failed';
  cover_url?: string;
  total_chapters: number;
  created_at: string;
}

export interface Chapter {
  id: string;
  book_id: string;
  title: string;
  order: number;
  status: 'Pending' | 'In Progress' | 'Completed' | 'Failed';
  duration_seconds?: number;
  audio_url?: string;
  signed_audio_url?: string;
}

export interface PlayerState {
  currentBook: Book | null;
  currentChapter: Chapter | null;
  isPlaying: boolean;
  volume: number;
  playbackSpeed: number;
  currentTime: number;
  duration: number;
  queue: Chapter[];
  
  // Actions
  setBook: (book: Book) => void;
  setChapter: (chapter: Chapter) => void;
  updateCurrentChapter: (chapter: Partial<Chapter>) => void;
  setPlaying: (isPlaying: boolean) => void;
  setVolume: (volume: number) => void;
  setPlaybackSpeed: (speed: number) => void;
  setCurrentTime: (time: number) => void;
  setDuration: (duration: number) => void;
  setQueue: (chapters: Chapter[]) => void;
  playNext: () => void;
  playPrevious: () => void;
}

