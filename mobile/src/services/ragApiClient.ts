/**
 * Configurable Cloud RAG API client with prefilled editable defaults.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import type { MockPaper, MockRequest } from './mockEngineClient';

export const API_URL_STORAGE_KEY = '@boardexam/api_url';
export const NOTEBOOK_URLS_KEY = '@boardexam/notebook_urls';

export const DEFAULT_RENDER_API_URL = 'https://upmsp-rag-mock-engine.onrender.com';

export const DEFAULT_NOTEBOOK_URLS: Record<string, string> = {
  Physics: 'https://notebook.google.com/notebook/a9fd5cf5-42dc-41fd-86bc-bf8b1c2ce977',
  Chemistry: 'https://notebook.google.com/notebook/569c3b38-23ca-4ca8-8b1a-565173ca8d19',
  Biology: 'https://notebook.google.com/notebook/f7311430-406a-42c5-807e-e262fe721ed0',
  Maths: 'https://notebook.google.com/notebook/556a2ec5-9f00-436d-8374-35f1490be022',
  English: 'https://notebook.google.com/notebook/c49db99d-c114-4a2a-8d52-f6361945ab8d',
  Hindi: 'https://notebook.google.com/notebook/a072af21-7bb2-4a46-b2da-37574cd93770',
};

export interface DoubtCitation {
  question_id: string;
  year: string;
  set_code: string;
  unit: string;
  text: string;
  answer: string;
  similarity_score: number;
}

export interface DoubtResponse {
  answer: string;
  citations: DoubtCitation[];
  grounded: boolean;
  mode: string;
}

export async function getApiBaseUrl(): Promise<string> {
  const saved = await AsyncStorage.getItem(API_URL_STORAGE_KEY);
  return (saved || process.env.EXPO_PUBLIC_RAG_API_URL || DEFAULT_RENDER_API_URL).replace(/\/$/, '');
}

export async function setApiBaseUrl(url: string): Promise<void> {
  await AsyncStorage.setItem(API_URL_STORAGE_KEY, url.trim().replace(/\/$/, ''));
}

export async function testApiHealth(urlOverride?: string): Promise<boolean> {
  const base = (urlOverride ?? (await getApiBaseUrl())).replace(/\/$/, '');
  if (!base) return false;
  try {
    const res = await fetch(`${base}/api/v1/health`);
    return res.ok;
  } catch {
    return false;
  }
}

export async function requestMockPaper(
  payload: MockRequest & { mode?: 'full' | 'chapter'; unit?: string; question_count?: number }
): Promise<MockPaper | null> {
  const base = await getApiBaseUrl();
  if (!base) return null;
  try {
    const res = await fetch(`${base}/api/v1/mocks/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    return res.ok ? ((await res.json()) as MockPaper) : null;
  } catch {
    return null;
  }
}

export async function askGroundedDoubt(
  subject: string,
  query: string,
  unit?: string
): Promise<DoubtResponse | null> {
  const base = await getApiBaseUrl();
  if (!base) return null;
  try {
    const res = await fetch(`${base}/api/v1/doubts/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ subject, query, unit }),
    });
    return res.ok ? ((await res.json()) as DoubtResponse) : null;
  } catch {
    return null;
  }
}

export function getMockPdfUrl(baseUrl: string, mockId: string): string {
  return `${baseUrl.replace(/\/$/, '')}/api/v1/mocks/${mockId}/pdf`;
}

export async function getNotebookUrls(): Promise<Record<string, string>> {
  const raw = await AsyncStorage.getItem(NOTEBOOK_URLS_KEY);
  const saved = raw ? (JSON.parse(raw) as Record<string, string>) : {};
  return { ...DEFAULT_NOTEBOOK_URLS, ...saved };
}

export async function saveNotebookUrls(map: Record<string, string>): Promise<void> {
  await AsyncStorage.setItem(NOTEBOOK_URLS_KEY, JSON.stringify(map));
}
