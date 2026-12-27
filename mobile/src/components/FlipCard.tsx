import React, { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { StudyPackFlashcard } from '../services/studyPackLoader';
import { COLORS } from '../theme';

interface FlipCardProps {
  card: StudyPackFlashcard;
  onKnowIt: () => void;
  onReviewAgain: () => void;
}

export function FlipCard({ card, onKnowIt, onReviewAgain }: FlipCardProps) {
  const [flipped, setFlipped] = useState(false);

  return (
    <View style={styles.wrapper}>
      <Pressable onPress={() => setFlipped((prev) => !prev)} style={styles.card}>
        <Text style={styles.badge}>{card.unit} • {flipped ? 'Answer' : 'Tap to Flip'}</Text>
        <Text style={styles.body}>{flipped ? card.back : card.front}</Text>
      </Pressable>
      <View style={styles.actions}>
        <Pressable onPress={() => { setFlipped(false); onReviewAgain(); }} style={[styles.btn, { backgroundColor: COLORS.mediumSoft }]}>
          <Text style={[styles.btnText, { color: COLORS.medium }]}>Review Again</Text>
        </Pressable>
        <Pressable onPress={() => { setFlipped(false); onKnowIt(); }} style={[styles.btn, { backgroundColor: COLORS.lowSoft }]}>
          <Text style={[styles.btnText, { color: COLORS.low }]}>Know It</Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { gap: 12 },
  card: { backgroundColor: COLORS.surface, borderRadius: 14, padding: 24, minHeight: 200, justifyContent: 'center', borderWidth: 1, borderColor: COLORS.border },
  badge: { fontSize: 12, fontWeight: '600', color: COLORS.primary, marginBottom: 12, textAlign: 'center' },
  body: { fontSize: 18, fontWeight: '600', color: COLORS.ink, textAlign: 'center', lineHeight: 26 },
  actions: { flexDirection: 'row', gap: 10 },
  btn: { flex: 1, paddingVertical: 12, borderRadius: 10, alignItems: 'center' },
  btnText: { fontSize: 14, fontWeight: '700' },
});
