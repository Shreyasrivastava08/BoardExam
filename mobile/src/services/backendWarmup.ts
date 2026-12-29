/**
 * Silent, deduplicated Render cold-start pre-warmer.
 * Never throws or surfaces alerts in Airplane Mode.
 */
import { getApiBaseUrl } from './ragApiClient';

export type WarmupStatus = 'idle' | 'waking' | 'ready' | 'offline';

const WARMUP_TIMEOUT_MS = 65_000;

let currentStatus: WarmupStatus = 'idle';
let inFlightPromise: Promise<WarmupStatus> | null = null;
const listeners = new Set<(status: WarmupStatus) => void>();

function setStatus(next: WarmupStatus): void {
  if (currentStatus === next) return;
  currentStatus = next;
  listeners.forEach((cb) => {
    try {
      cb(next);
    } catch {
      // Ignore subscriber errors so warmup stays silent.
    }
  });
}

export function getWarmupStatus(): WarmupStatus {
  return currentStatus;
}

export function subscribeWarmup(cb: (status: WarmupStatus) => void): () => void {
  listeners.add(cb);
  cb(currentStatus);
  return () => {
    listeners.delete(cb);
  };
}

export function warmupBackend(): Promise<WarmupStatus> {
  if (inFlightPromise) return inFlightPromise;
  if (currentStatus === 'ready') return Promise.resolve('ready');

  const task = (async (): Promise<WarmupStatus> => {
    setStatus('waking');
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), WARMUP_TIMEOUT_MS);

    try {
      const base = (await getApiBaseUrl()).replace(/\/$/, '');
      if (!base) {
        setStatus('offline');
        return 'offline';
      }
      const res = await fetch(`${base}/api/v1/health`, {
        method: 'GET',
        signal: controller.signal,
      });
      const next: WarmupStatus = res.ok ? 'ready' : 'offline';
      setStatus(next);
      return next;
    } catch {
      setStatus('offline');
      return 'offline';
    } finally {
      clearTimeout(timer);
      inFlightPromise = null;
    }
  })();

  inFlightPromise = task;
  return task;
}
