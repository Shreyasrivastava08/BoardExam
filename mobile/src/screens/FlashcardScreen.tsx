import React, { useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { FlipCard } from '../components/FlipCard';
import {
  OFFLINE_SUBJECT_IDS,
  getReviewQueue,
  hydrateOfflinePack,
  updateReviewQueue,
} from '../services/offlinePackStore';
import type { StudyPackFlashcard } from '../services/studyPackLoader';
import { COLORS } from '../theme';

interface FlashcardScreenProps {
  subjectId?: string;
}

const SUBJECT_CHIPS = ['ALL', ...OFFLINE_SUBJECT_IDS];

export function FlashcardScreen({ subjectId = 'ALL' }: FlashcardScreenProps) {
  const [selectedSubject, setSelectedSubject] = useState(subjectId);
  const [cards, setCards] = useState<StudyPackFlashcard[]>([]);
  const [index, setIndex] = useState(0);
  const [queueCount, setQueueCount] = useState(0);

  useEffect(() => {
    setIndex(0);
    void hydrateOfflinePack(selectedSubject).then((pack) => setCards(pack.flashcards));
    void getReviewQueue(selectedSubject).then((q) => setQueueCount(q.length));
  }, [selectedSubject]);

  const currentIdx = cards.length > 0 ? index % cards.length : 0;
  const current = cards[currentIdx];
  const labelFor = (id: string) => (id === 'ALL' ? 'All Subjects' : id.replace(/^\d+-/, ''));

  const handleMark = async (reviewAgain: boolean) => {
    if (!current) return;
    const nextQueue = await updateReviewQueue(selectedSubject, current.id, reviewAgain);
    setQueueCount(nextQueue.length);
    setIndex((i) => i + 1);
  };

  return (
    <ScrollView style={styles.root} contentContainerStyle={styles.content}>
      <Text style={styles.heading}>Flashcards — {labelFor(selectedSubject)}</Text>
      <Text style={styles.sub}>
        Card {cards.length > 0 ? currentIdx + 1 : 0} of {cards.length} • Review Queue: {queueCount}
      </Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
        {SUBJECT_CHIPS.map((id) => (
          <Pressable
            key={id}
            onPress={() => setSelectedSubject(id)}
            style={[styles.chip, selectedSubject === id && styles.chipActive]}
          >
            <Text style={[styles.chipText, selectedSubject === id && styles.chipTextActive]}>
              {labelFor(id)}
            </Text>
          </Pressable>
        ))}
      </ScrollView>
      {current ? (
        <FlipCard
          card={current}
          onKnowIt={() => void handleMark(false)}
          onReviewAgain={() => void handleMark(true)}
        />
      ) : (
        <Text style={styles.empty}>No flashcards cached yet.</Text>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 16 },
  heading: { fontSize: 18, fontWeight: '700', color: COLORS.ink },
  sub: { fontSize: 13, color: COLORS.muted, marginBottom: 10 },
  chips: { marginBottom: 14 },
  chip: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 16, backgroundColor: COLORS.slateSoft, marginRight: 8 },
  chipActive: { backgroundColor: COLORS.primary },
  chipText: { fontSize: 12, fontWeight: '600', color: COLORS.ink },
  chipTextActive: { color: COLORS.surface },
  empty: { fontSize: 14, color: COLORS.muted, textAlign: 'center', marginTop: 40 },
});
