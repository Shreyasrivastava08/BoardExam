import AsyncStorage from '@react-native-async-storage/async-storage';
import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { SUBJECT_BUNDLES, SUBJECT_LIST, type SubjectMeta } from '../data/subjects';
import type { QuestionItem, QuestionsBundle, SubjectSlug } from '../types';

const ACTIVE_SUBJECT_KEY = 'upboard_active_subject_v1';

interface SubjectContextValue {
  activeSlug: SubjectSlug;
  subjectMeta: SubjectMeta;
  bundle: QuestionsBundle;
  questionsById: Record<number, QuestionItem>;
  chapterNames: string[];
  setActiveSubject: (slug: SubjectSlug) => void;
}

const SubjectContext = createContext<SubjectContextValue | null>(null);

export function SubjectProvider({ children }: { children: React.ReactNode }) {
  const [activeSlug, setActiveSlug] = useState<SubjectSlug>('physics');

  useEffect(() => {
    AsyncStorage.getItem(ACTIVE_SUBJECT_KEY)
      .then((saved) => {
        if (saved && saved in SUBJECT_BUNDLES) setActiveSlug(saved as SubjectSlug);
      })
      .catch(() => {});
  }, []);

  const setActiveSubject = useCallback((slug: SubjectSlug) => {
    setActiveSlug(slug);
    AsyncStorage.setItem(ACTIVE_SUBJECT_KEY, slug).catch(() => {});
  }, []);

  const value = useMemo<SubjectContextValue>(() => {
    const bundle = SUBJECT_BUNDLES[activeSlug];
    const subjectMeta = SUBJECT_LIST.find((s) => s.slug === activeSlug) ?? SUBJECT_LIST[0];
    const questionsById = Object.fromEntries(bundle.questions.map((q) => [q.id, q]));
    const chapterNames = ['All', ...Array.from(new Set(bundle.questions.map((q) => q.chapter)))];
    return { activeSlug, subjectMeta, bundle, questionsById, chapterNames, setActiveSubject };
  }, [activeSlug, setActiveSubject]);

  return <SubjectContext.Provider value={value}>{children}</SubjectContext.Provider>;
}

export function useSubject() {
  const ctx = useContext(SubjectContext);
  if (!ctx) throw new Error('useSubject must be used inside SubjectProvider');
  return ctx;
}
