import axios from 'axios';
import { Book, Chapter } from '../types';

const api = axios.create({
  baseURL: '/api',
});

export const bookService = {
  listBooks: async () => {
    const { data } = await api.get<Book[]>('/books');
    return data;
  },
  
  getBook: async (id: string) => {
    const { data } = await api.get<Book>(`/books/${id}`);
    return data;
  },
  
  uploadBook: async (file: File, title?: string, author?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    if (title) formData.append('title', title);
    if (author) formData.append('author', author);
    
    const { data } = await api.post('/books/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },
  
  getBookStatus: async (id: string) => {
    const { data } = await api.get(`/books/${id}/status`);
    return data;
  }
};

export const chapterService = {
  listChapters: async (bookId: string) => {
    const { data } = await api.get<Chapter[]>(`/chapters/book/${bookId}`);
    return data;
  },
  
  getChapterAudioUrl: async (chapterId: string) => {
    const { data } = await api.get<{ audio_url: string }>(`/chapters/${chapterId}/audio-url`);
    return data;
  }
};

