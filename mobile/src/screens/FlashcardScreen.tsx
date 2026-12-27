import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { FlipCard } from '../components/FlipCard';
import { getReviewQueue, hydrateOfflinePack, updateReviewQueue } from '../services/offlinePackStore';
import type { StudyPackFlashcard } from '../services/studyPackLoader';
import { COLORS } from '../theme';

interface FlashcardScreenProps {
  subjectId?: string;
}

export function FlashcardScreen({ subjectId = '151-Physics' }: FlashcardScreenProps) {
  const [cards, setCards] = useState<StudyPackFlashcard[]>([]);
  const [index, setIndex] = useState(0);
  const [queueCount, setQueueCount] = useState(0);

  useEffect(() => {
    void hydrateOfflinePack(subjectId).then((pack) => setCards(pack.flashcards));
    void getReviewQueue(subjectId).then((q) => setQueueCount(q.length));
  }, [subjectId]);

  const current = cards[index % Math.max(1, cards.length)];

  const handleMark = async (reviewAgain: boolean) => {
    if (!current) return;
    const nextQueue = await updateReviewQueue(subjectId, current.id, reviewAgain);
    setQueueCount(nextQueue.length);
    setIndex((i) => i + 1);
  };

  return (
    <View style={styles.root}>
      <Text style={styles.heading}>Flashcards — {subjectId}</Text>
      <Text style={styles.sub}>Review Queue: {queueCount} card(s)</Text>
      {current ? (
        <FlipCard
          card={current}
          onKnowIt={() => void handleMark(false)}
          onReviewAgain={() => void handleMark(true)}
        />
      ) : (
        <Text style={styles.empty}>No flashcards cached yet.</Text>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg, padding: 16 },
  heading: { fontSize: 18, fontWeight: '700', color: COLORS.ink },
  sub: { fontSize: 13, color: COLORS.muted, marginBottom: 16 },
  empty: { fontSize: 14, color: COLORS.muted, textAlign: 'center', marginTop: 40 },
});
