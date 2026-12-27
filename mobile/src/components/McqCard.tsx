import React, { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { StudyPackMcq } from '../services/studyPackLoader';
import { COLORS } from '../theme';

interface McqCardProps {
  item: StudyPackMcq;
  bookmarked: boolean;
  onToggleBookmark: (id: string) => void;
  onAnswer: (id: string, isCorrect: boolean) => void;
}

export function McqCard({ item, bookmarked, onToggleBookmark, onAnswer }: McqCardProps) {
  const [selected, setSelected] = useState<number | null>(null);

  const handleSelect = (idx: number) => {
    if (selected !== null) return;
    setSelected(idx);
    onAnswer(item.id, idx === item.answer_index);
  };

  return (
    <View style={styles.card}>
      <View style={styles.header}>
        <Text style={styles.unit}>{item.unit}</Text>
        <Pressable onPress={() => onToggleBookmark(item.id)}>
          <Text style={styles.bookmark}>{bookmarked ? '★ Saved' : '☆ Save'}</Text>
        </Pressable>
      </View>
      <Text style={styles.question}>{item.question}</Text>
      {item.options.map((opt, idx) => {
        const isPicked = selected === idx;
        const isRight = selected !== null && idx === item.answer_index;
        const bg = isRight ? COLORS.lowSoft : isPicked ? COLORS.highSoft : COLORS.bg;
        return (
          <Pressable key={idx} onPress={() => handleSelect(idx)} style={[styles.option, { backgroundColor: bg }]}>
            <Text style={styles.optionText}>{opt}</Text>
          </Pressable>
        );
      })}
      {selected !== null && (
        <Text style={styles.explanation}>{item.explanation || 'No explanation provided.'}</Text>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, padding: 14, borderRadius: 12, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  header: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 6 },
  unit: { fontSize: 12, fontWeight: '600', color: COLORS.primary },
  bookmark: { fontSize: 12, fontWeight: '600', color: COLORS.medium },
  question: { fontSize: 15, fontWeight: '600', color: COLORS.ink, marginBottom: 10 },
  option: { padding: 10, borderRadius: 8, marginBottom: 6, borderWidth: 1, borderColor: COLORS.border },
  optionText: { fontSize: 14, color: COLORS.ink },
  explanation: { fontSize: 13, color: COLORS.muted, marginTop: 6, fontStyle: 'italic' },
});
