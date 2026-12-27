import React, { useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { McqCard } from '../components/McqCard';
import { getBookmarks, hydrateOfflinePack, toggleBookmark } from '../services/offlinePackStore';
import { enqueueSolvedItems } from '../services/progressSyncQueue';
import type { StudyPackMcq } from '../services/studyPackLoader';
import { COLORS } from '../theme';

interface OfflineMcqScreenProps {
  subjectId?: string;
}

export function OfflineMcqScreen({ subjectId = '151-Physics' }: OfflineMcqScreenProps) {
  const [mcqs, setMcqs] = useState<StudyPackMcq[]>([]);
  const [unitFilter, setUnitFilter] = useState('All');
  const [bookmarks, setBookmarks] = useState<string[]>([]);
  const [stats, setStats] = useState({ attempted: 0, correct: 0 });

  useEffect(() => {
    void hydrateOfflinePack(subjectId).then((pack) => setMcqs(pack.mcqs));
    void getBookmarks().then(setBookmarks);
  }, [subjectId]);

  const units = ['All', ...Array.from(new Set(mcqs.map((m) => m.unit)))];
  const visible = unitFilter === 'All' ? mcqs : mcqs.filter((m) => m.unit === unitFilter);

  const handleAnswer = (id: string, isCorrect: boolean) => {
    setStats((s) => ({ attempted: s.attempted + 1, correct: s.correct + (isCorrect ? 1 : 0) }));
    void enqueueSolvedItems({ user_id: 'default', question_ids: [id], cluster_ids: [] });
  };

  return (
    <ScrollView style={styles.root} contentContainerStyle={styles.content}>
      <Text style={styles.heading}>Offline MCQs — {subjectId}</Text>
      <Text style={styles.sub}>Accuracy: {stats.correct}/{stats.attempted}</Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
        {units.map((u) => (
          <Pressable key={u} onPress={() => setUnitFilter(u)} style={[styles.chip, unitFilter === u && styles.chipActive]}>
            <Text style={[styles.chipText, unitFilter === u && styles.chipTextActive]}>{u}</Text>
          </Pressable>
        ))}
      </ScrollView>
      <View>
        {visible.map((item) => (
          <McqCard
            key={item.id}
            item={item}
            bookmarked={bookmarks.includes(item.id)}
            onToggleBookmark={(id) => void toggleBookmark(id).then(setBookmarks)}
            onAnswer={handleAnswer}
          />
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 16 },
  heading: { fontSize: 18, fontWeight: '700', color: COLORS.ink },
  sub: { fontSize: 13, color: COLORS.muted, marginBottom: 10 },
  chips: { marginBottom: 12 },
  chip: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 16, backgroundColor: COLORS.slateSoft, marginRight: 8 },
  chipActive: { backgroundColor: COLORS.primary },
  chipText: { fontSize: 12, fontWeight: '600', color: COLORS.ink },
  chipTextActive: { color: COLORS.surface },
});
