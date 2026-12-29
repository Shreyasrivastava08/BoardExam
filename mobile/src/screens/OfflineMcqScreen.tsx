import React, { useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { McqCard } from '../components/McqCard';
import {
  OFFLINE_SUBJECT_IDS,
  getBookmarks,
  hydrateOfflinePack,
  toggleBookmark,
} from '../services/offlinePackStore';
import { enqueueSolvedItems } from '../services/progressSyncQueue';
import type { StudyPackMcq } from '../services/studyPackLoader';
import { logMistake } from '../stores/mistakeLogStore';
import { COLORS } from '../theme';

interface OfflineMcqScreenProps {
  subjectId?: string;
}

const SUBJECT_CHIPS = ['ALL', ...OFFLINE_SUBJECT_IDS];

export function OfflineMcqScreen({ subjectId = 'ALL' }: OfflineMcqScreenProps) {
  const [selectedSubject, setSelectedSubject] = useState(subjectId);
  const [mcqs, setMcqs] = useState<StudyPackMcq[]>([]);
  const [unitFilter, setUnitFilter] = useState('All');
  const [bookmarks, setBookmarks] = useState<string[]>([]);
  const [stats, setStats] = useState({ attempted: 0, correct: 0 });
  const [showKey, setShowKey] = useState(false);

  useEffect(() => {
    setUnitFilter('All');
    void hydrateOfflinePack(selectedSubject).then((pack) => setMcqs(pack.mcqs));
    void getBookmarks().then(setBookmarks);
  }, [selectedSubject]);

  const units = ['All', ...Array.from(new Set(mcqs.map((m) => m.unit)))];
  const visible = unitFilter === 'All' ? mcqs : mcqs.filter((m) => m.unit === unitFilter);

  const handleAnswer = (id: string, isCorrect: boolean) => {
    setStats((s) => ({ attempted: s.attempted + 1, correct: s.correct + (isCorrect ? 1 : 0) }));
    if (!isCorrect) {
      const item = mcqs.find((m) => m.id === id);
      if (item) {
        void logMistake({
          questionId: item.id,
          subject: selectedSubject,
          prompt: item.question,
          options: item.options,
          correctAnswer: item.correct_answer || item.options[item.answer_index] || '',
          explanation: item.explanation || item.solution_steps?.join(' '),
          source: 'mcq',
        });
      }
    }
    void enqueueSolvedItems({ user_id: 'default', question_ids: [id], cluster_ids: [] });
  };

  const labelFor = (id: string) => (id === 'ALL' ? 'All Subjects' : id.replace(/^\d+-/, ''));

  return (
    <SafeAreaView style={styles.root} edges={['left', 'right']}>
    <ScrollView style={styles.root} contentContainerStyle={styles.content}>
      <Text style={styles.heading}>Offline MCQs — {labelFor(selectedSubject)}</Text>
      <Text style={styles.sub}>
        Showing {visible.length} of {mcqs.length} questions • Accuracy: {stats.correct}/{stats.attempted}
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
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
        {units.map((u) => (
          <Pressable
            key={u}
            onPress={() => setUnitFilter(u)}
            style={[styles.chip, unitFilter === u && styles.unitChipActive]}
          >
            <Text style={[styles.chipText, unitFilter === u && styles.chipTextActive]}>{u}</Text>
          </Pressable>
        ))}
      </ScrollView>
      <View>
        {visible.map((item, idx) => (
          <View key={item.id}>
            <Text style={styles.counter}>Question {idx + 1} of {visible.length}</Text>
            <McqCard
              item={item}
              bookmarked={bookmarks.includes(item.id)}
              onToggleBookmark={(id) => void toggleBookmark(id).then(setBookmarks)}
              onAnswer={handleAnswer}
              subject={selectedSubject}
              autoLogMistake={false}
            />
          </View>
        ))}
      </View>
      <Pressable onPress={() => setShowKey((k) => !k)} style={styles.keyBtn}>
        <Text style={styles.keyBtnText}>{showKey ? 'पूरी उत्तर कुंजी छिपाएँ' : 'पूरी उत्तर कुंजी देखें'}</Text>
      </Pressable>
      {showKey && (
        <View style={styles.keyBox}>
          {visible.map((m, i) => (
            <Text key={m.id} style={styles.keyRow}>
              Q{i + 1}: {m.correct_answer || m.options[m.answer_index]}
            </Text>
          ))}
        </View>
      )}
    </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 16, paddingBottom: 32 },
  heading: { fontSize: 18, fontWeight: '700', color: COLORS.ink },
  sub: { fontSize: 13, color: COLORS.muted, marginBottom: 10 },
  counter: { fontSize: 11, fontWeight: '700', color: COLORS.muted, marginBottom: 4 },
  chips: { marginBottom: 10 },
  chip: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 16, backgroundColor: COLORS.slateSoft, marginRight: 8 },
  chipActive: { backgroundColor: COLORS.primary },
  unitChipActive: { backgroundColor: COLORS.low },
  chipText: { fontSize: 12, fontWeight: '600', color: COLORS.ink },
  chipTextActive: { color: COLORS.surface },
  keyBtn: { backgroundColor: COLORS.primary, padding: 12, borderRadius: 8, alignItems: 'center', marginTop: 8 },
  keyBtnText: { color: COLORS.surface, fontWeight: '700', fontSize: 13 },
  keyBox: { backgroundColor: COLORS.surface, padding: 12, borderRadius: 8, marginTop: 8, borderWidth: 1, borderColor: COLORS.border },
  keyRow: { fontSize: 12, color: COLORS.ink, marginBottom: 4, fontWeight: '600' },
});
