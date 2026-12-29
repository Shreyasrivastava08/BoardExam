import React, { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { StudyPackMcq } from '../services/studyPackLoader';
import { logMistake } from '../stores/mistakeLogStore';
import { COLORS } from '../theme';

interface McqCardProps {
  item: StudyPackMcq;
  bookmarked: boolean;
  onToggleBookmark: (id: string) => void;
  onAnswer: (id: string, isCorrect: boolean) => void;
  subject?: string;
  autoLogMistake?: boolean;
}

export function McqCard({
  item,
  bookmarked,
  onToggleBookmark,
  onAnswer,
  subject = 'general',
  autoLogMistake = true,
}: McqCardProps) {
  const [selected, setSelected] = useState<number | null>(null);
  const [showSolution, setShowSolution] = useState(false);

  const handleSelect = (idx: number) => {
    if (selected !== null) return;
    const isCorrect = idx === item.answer_index;
    setSelected(idx);
    setShowSolution(true);
    if (!isCorrect && autoLogMistake) {
      void logMistake({
        questionId: item.id,
        subject,
        prompt: item.question,
        options: item.options,
        correctAnswer: item.correct_answer || item.options[item.answer_index] || '',
        explanation: item.explanation || item.solution_steps?.join(' '),
        source: 'mcq',
      });
    }
    onAnswer(item.id, isCorrect);
  };

  const reveal = selected !== null || showSolution;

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
        const isRight = reveal && idx === item.answer_index;
        const bg = isRight ? COLORS.lowSoft : isPicked ? COLORS.highSoft : COLORS.bg;
        return (
          <Pressable key={idx} onPress={() => handleSelect(idx)} style={[styles.option, { backgroundColor: bg }]}>
            <Text style={styles.optionText}>{String.fromCharCode(65 + idx)}) {opt}</Text>
          </Pressable>
        );
      })}
      <Pressable onPress={() => setShowSolution((s) => !s)} style={styles.toggleBtn}>
        <Text style={styles.toggleText}>{reveal ? 'उत्तर व हल छिपाएँ' : 'उत्तर व हल देखें'}</Text>
      </Pressable>
      {reveal && (
        <View style={styles.solBox}>
          <Text style={styles.ans}>सही उत्तर: {item.correct_answer || item.options[item.answer_index]}</Text>
          {(item.solution_steps ?? [item.explanation]).map((step, i) => (
            <Text key={i} style={styles.step}>{i + 1}. {step}</Text>
          ))}
          {item.quick_tip ? <Text style={styles.tip}>टिप: {item.quick_tip}</Text> : null}
        </View>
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
  toggleBtn: { marginTop: 4, paddingVertical: 6 },
  toggleText: { fontSize: 12, fontWeight: '700', color: COLORS.primary },
  solBox: { backgroundColor: COLORS.bg, padding: 10, borderRadius: 8, marginTop: 4 },
  ans: { fontSize: 13, fontWeight: '700', color: COLORS.low, marginBottom: 4 },
  step: { fontSize: 12, color: COLORS.ink, marginBottom: 2 },
  tip: { fontSize: 12, color: COLORS.medium, marginTop: 4, fontWeight: '600' },
});
