import AsyncStorage from '@react-native-async-storage/async-storage';
import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { NEXT_STATUS } from '../theme';
import type { RevisionStatus, SubjectSlug } from '../types';

const keyFor = (subject: SubjectSlug, id: number) => `status_${subject}_${id}`;

interface RevisionContextValue {
  getStatus: (subject: SubjectSlug, id: number) => RevisionStatus;
  cycleStatus: (subject: SubjectSlug, id: number) => void;
  getMasteredCount: (subject: SubjectSlug) => number;
}

const RevisionContext = createContext<RevisionContextValue | null>(null);

export function RevisionProvider({ children }: { children: React.ReactNode }) {
  const [statuses, setStatuses] = useState<Record<string, RevisionStatus>>({});

  useEffect(() => {
    AsyncStorage.getAllKeys()
      .then((keys) => keys.filter((k) => k.startsWith('status_')))
      .then((statusKeys) => AsyncStorage.multiGet(statusKeys))
      .then((pairs) => {
        const loaded: Record<string, RevisionStatus> = {};
        for (const [k, v] of pairs) {
          if (v === 'Not Started' || v === 'Needs Revision' || v === 'Mastered') loaded[k] = v;
        }
        setStatuses(loaded);
      })
      .catch(() => {});
  }, []);

  const getStatus = useCallback(
    (subject: SubjectSlug, id: number): RevisionStatus =>
      statuses[keyFor(subject, id)] ?? 'Not Started',
    [statuses]
  );

  const cycleStatus = useCallback((subject: SubjectSlug, id: number) => {
    const k = keyFor(subject, id);
    setStatuses((prev) => {
      const next = NEXT_STATUS[prev[k] ?? 'Not Started'];
      AsyncStorage.setItem(k, next).catch(() => {});
      return { ...prev, [k]: next };
    });
  }, []);

  const getMasteredCount = useCallback(
    (subject: SubjectSlug) => {
      const prefix = `status_${subject}_`;
      return Object.entries(statuses).filter(
        ([k, v]) => k.startsWith(prefix) && v === 'Mastered'
      ).length;
    },
    [statuses]
  );

  return (
    <RevisionContext.Provider value={{ getStatus, cycleStatus, getMasteredCount }}>
      {children}
    </RevisionContext.Provider>
  );
}

export function useRevision() {
  const ctx = useContext(RevisionContext);
  if (!ctx) throw new Error('useRevision must be used inside RevisionProvider');
  return ctx;
}
