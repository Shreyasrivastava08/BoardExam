import AsyncStorage from '@react-native-async-storage/async-storage';
import { useCallback, useEffect, useState } from 'react';
import type { SubjectSlug } from '../types';

const keyFor = (subject: SubjectSlug, trackId: string) => `audio_done_${subject}_${trackId}`;

export function useAudioProgress() {
  const [doneMap, setDoneMap] = useState<Record<string, boolean>>({});

  useEffect(() => {
    AsyncStorage.getAllKeys()
      .then((keys) => keys.filter((k) => k.startsWith('audio_done_')))
      .then((audioKeys) => AsyncStorage.multiGet(audioKeys))
      .then((pairs) => {
        const next: Record<string, boolean> = {};
        for (const [k, v] of pairs) {
          if (v === '1') next[k] = true;
        }
        setDoneMap(next);
      })
      .catch(() => {});
  }, []);

  const isListened = useCallback(
    (subject: SubjectSlug, trackId: string): boolean => Boolean(doneMap[keyFor(subject, trackId)]),
    [doneMap]
  );

  const toggleListened = useCallback((subject: SubjectSlug, trackId: string) => {
    const k = keyFor(subject, trackId);
    setDoneMap((prev) => {
      const nextVal = !prev[k];
      if (nextVal) AsyncStorage.setItem(k, '1').catch(() => {});
      else AsyncStorage.removeItem(k).catch(() => {});
      return { ...prev, [k]: nextVal };
    });
  }, []);

  return { isListened, toggleListened };
}
