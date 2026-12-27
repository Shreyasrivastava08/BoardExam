/**
 * Configurable Cloud RAG API client using standard fetch and AsyncStorage.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import type { MockPaper, MockRequest } from './mockEngineClient';

export const API_URL_STORAGE_KEY = '@boardexam/api_url';
export const NOTEBOOK_URLS_KEY = '@boardexam/notebook_urls';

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
  return (saved || process.env.EXPO_PUBLIC_RAG_API_URL || '').replace(/\/$/, '');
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
  return raw ? (JSON.parse(raw) as Record<string, string>) : {};
}

export async function saveNotebookUrls(map: Record<string, string>): Promise<void> {
  await AsyncStorage.setItem(NOTEBOOK_URLS_KEY, JSON.stringify(map));
}
