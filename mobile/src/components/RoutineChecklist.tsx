import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { COLORS } from '../theme';

interface RoutineChecklistProps {
  drillDone: boolean;
  mockDone: boolean;
  streakDays: number;
}

export function RoutineChecklist({ drillDone, mockDone, streakDays }: RoutineChecklistProps) {
  const doneCount = (drillDone ? 1 : 0) + (mockDone ? 1 : 0);
  const pct = `${doneCount * 50}%` as const;

  return (
    <View style={styles.card}>
      <View style={styles.row}>
        <Text style={styles.title}>Today&apos;s UPMSP Study Loop</Text>
        <Text style={styles.streak}>🔥 {streakDays}d streak</Text>
      </View>
      <View style={styles.track}><View style={[styles.fill, { width: pct }]} /></View>
      <Text style={styles.item}>{drillDone ? '✅' : '⬜'} Daily Offline Drill (MCQs & Flashcards)</Text>
      <Text style={styles.item}>{mockDone ? '✅' : '⬜'} 2:00–5:15 PM Timed Mock Slot</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: COLORS.border, marginBottom: 12 },
  row: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 8 },
  title: { fontSize: 15, fontWeight: '700', color: COLORS.ink },
  streak: { fontSize: 13, fontWeight: '700', color: COLORS.medium },
  track: { height: 8, backgroundColor: COLORS.slateSoft, borderRadius: 4, marginBottom: 10, overflow: 'hidden' },
  fill: { height: '100%', backgroundColor: COLORS.low },
  item: { fontSize: 13, color: COLORS.muted, marginBottom: 4 },
});
