import React, { useEffect, useState } from 'react';
import { Linking, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { RoutineChecklist } from '../components/RoutineChecklist';
import { LanguageDrillsCard } from '../components/study/LanguageDrillsCard';
import { MindMapTreeCard } from '../components/study/MindMapTreeCard';
import { PracticalChecklistCard } from '../components/study/PracticalChecklistCard';
import { RetryMistakesCard } from '../components/study/RetryMistakesCard';
import { getNotebookUrls } from '../services/ragApiClient';
import { COLORS } from '../theme';

const SUBJECTS = ['Physics', 'Chemistry', 'Biology', 'Maths', 'English', 'Hindi'];

interface DailyLoopScreenProps {
  onOpenDrill?: () => void;
  onOpenMock?: () => void;
  onOpenDoubt?: () => void;
  drillDone?: boolean;
  mockDone?: boolean;
  streakDays?: number;
}

export function DailyLoopScreen({
  onOpenDrill,
  onOpenMock,
  onOpenDoubt,
  drillDone = false,
  mockDone = false,
  streakDays = 1,
}: DailyLoopScreenProps) {
  const [links, setLinks] = useState<Record<string, string>>({});

  useEffect(() => {
    void getNotebookUrls().then(setLinks);
  }, []);

  const openNotebook = (subj: string) => {
    const url = links[subj] || 'https://notebooklm.google.com/';
    void Linking.openURL(url);
  };

  return (
    <ScrollView style={styles.root} contentContainerStyle={styles.content}>
      <RoutineChecklist drillDone={drillDone} mockDone={mockDone} streakDays={streakDays} />

      <Pressable onPress={onOpenMock} style={styles.heroCard}>
        <Text style={styles.heroTag}>2:00 – 5:15 PM UPMSP SLOT</Text>
        <Text style={styles.heroTitle}>{mockDone ? 'Mock Completed Today!' : 'Start Timed Board Mock'}</Text>
        <Text style={styles.heroSub}>15 min Reading + 180 min Writing • Zero Negative Marking</Text>
      </Pressable>

      <View style={styles.row}>
        <Pressable onPress={onOpenDrill} style={styles.shortcut}>
          <Text style={styles.shortcutTitle}>Offline Drill</Text>
          <Text style={styles.shortcutSub}>MCQs &amp; Flashcards</Text>
        </Pressable>
        <Pressable onPress={onOpenDoubt} style={styles.shortcut}>
          <Text style={styles.shortcutTitle}>Quick Doubt Ask</Text>
          <Text style={styles.shortcutSub}>Grounded PYQ RAG</Text>
        </Pressable>
      </View>

      <RetryMistakesCard />
      <MindMapTreeCard />
      <LanguageDrillsCard />
      <PracticalChecklistCard />

      <Text style={styles.section}>Deep Concept Revision (Gemini Notebooks)</Text>
      <View style={styles.grid}>
        {SUBJECTS.map((subj) => (
          <Pressable key={subj} onPress={() => openNotebook(subj)} style={styles.subjCard}>
            <Text style={styles.subjText}>{subj}</Text>
            <Text style={styles.subjSub}>Open Notebook ↗</Text>
          </Pressable>
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 16 },
  heroCard: { backgroundColor: COLORS.primary, borderRadius: 12, padding: 16, marginBottom: 12 },
  heroTag: { fontSize: 11, fontWeight: '700', color: COLORS.primarySoft },
  heroTitle: { fontSize: 18, fontWeight: '800', color: COLORS.surface, marginTop: 4 },
  heroSub: { fontSize: 12, color: COLORS.primarySoft, marginTop: 4 },
  row: { flexDirection: 'row', gap: 10, marginBottom: 14 },
  shortcut: { flex: 1, backgroundColor: COLORS.surface, padding: 12, borderRadius: 10, borderWidth: 1, borderColor: COLORS.border },
  shortcutTitle: { fontSize: 14, fontWeight: '700', color: COLORS.ink },
  shortcutSub: { fontSize: 12, color: COLORS.muted, marginTop: 2 },
  section: { fontSize: 14, fontWeight: '700', color: COLORS.ink, marginBottom: 8 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  subjCard: { width: '48%', backgroundColor: COLORS.surface, padding: 12, borderRadius: 10, borderWidth: 1, borderColor: COLORS.border },
  subjText: { fontSize: 14, fontWeight: '700', color: COLORS.ink },
  subjSub: { fontSize: 11, color: COLORS.primary, marginTop: 2 },
});
