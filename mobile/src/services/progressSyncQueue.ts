/**
 * Offline-first sync queue persisting solved question/cluster IDs until API is reachable.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { getApiBaseUrl } from './ragApiClient';

const SYNC_QUEUE_KEY = '@boardexam/sync_queue';

export interface SyncQueueItem {
  user_id: string;
  question_ids: string[];
  cluster_ids: string[];
  mock_id?: string;
  score?: number;
  created_at: string;
}

export async function getPendingSyncQueue(): Promise<SyncQueueItem[]> {
  const raw = await AsyncStorage.getItem(SYNC_QUEUE_KEY);
  return raw ? (JSON.parse(raw) as SyncQueueItem[]) : [];
}

export async function enqueueSolvedItems(item: Omit<SyncQueueItem, 'created_at'>): Promise<number> {
  const queue = await getPendingSyncQueue();
  queue.push({ ...item, created_at: new Date().toISOString() });
  await AsyncStorage.setItem(SYNC_QUEUE_KEY, JSON.stringify(queue));
  await flushSyncQueue();
  return (await getPendingSyncQueue()).length;
}

export async function flushSyncQueue(): Promise<{ flushed: number; remaining: number }> {
  const base = await getApiBaseUrl();
  const queue = await getPendingSyncQueue();
  if (!base || queue.length === 0) {
    return { flushed: 0, remaining: queue.length };
  }
  const remaining: SyncQueueItem[] = [];
  let flushed = 0;
  for (const item of queue) {
    try {
      const res = await fetch(`${base}/api/v1/progress/mark-solved`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(item),
      });
      if (res.ok) flushed += 1;
      else remaining.push(item);
    } catch {
      remaining.push(item);
    }
  }
  await AsyncStorage.setItem(SYNC_QUEUE_KEY, JSON.stringify(remaining));
  return { flushed, remaining: remaining.length };
}
