import React, { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { ShiftModeBanner } from '../components/exam/ShiftModeBanner';
import { OrChoiceGroup } from '../components/OrChoiceGroup';
import { useExamTimer } from '../hooks/useExamTimer';
import type { MockPaper } from '../services/mockEngineClient';
import { enqueueSolvedItems } from '../services/progressSyncQueue';
import { COLORS } from '../theme';

interface MockExamScreenProps {
  paper: MockPaper;
  onSubmitPaper: (
    paper: MockPaper,
    selectedOrIds: Record<string, string>,
    selectedAnswers?: Record<string, number>
  ) => void;
}

export function MockExamScreen({ paper, onSubmitPaper }: MockExamScreenProps) {
  const [activeSec, setActiveSec] = useState(0);
  const [orChoice, setOrChoice] = useState<Record<string, string>>({});
  const [selectedAnswers] = useState<Record<string, number>>({});

  const submitAll = () => {
    const qIds: string[] = [];
    const cIds: string[] = [];
    paper.sections.forEach((sec) => {
      sec.questions.forEach((q) => { qIds.push(q.id); cIds.push(q.cluster_id); });
      sec.or_slots.forEach((slot) => {
        const picked = orChoice[`${sec.code}${slot.slot_number}`] || slot.primary.id;
        qIds.push(picked);
        cIds.push(picked === slot.primary.id ? slot.primary.cluster_id : slot.alternative.cluster_id);
      });
    });
    void enqueueSolvedItems({ user_id: 'default', question_ids: qIds, cluster_ids: cIds, mock_id: paper.paper_id });
    onSubmitPaper(paper, orChoice, selectedAnswers);
  };

  const timer = useExamTimer(paper.reading_minutes, paper.writing_minutes, submitAll);
  const sec = paper.sections[activeSec] ?? paper.sections[0];
  const isReading = timer.phase === 'reading';

  return (
    <ScrollView style={styles.root} contentContainerStyle={styles.content}>
      <View style={[styles.banner, isReading ? styles.reading : styles.writing]}>
        <Text style={styles.bannerTitle}>
          {isReading ? `Reading Time (${timer.formatted})` : `Writing Time (${timer.formatted})`}
        </Text>
        <Text style={styles.bannerSub}>
          Max Marks: {paper.total_marks} • कोई नेगेटिव मार्किंग नहीं
        </Text>
        {isReading && (
          <Pressable onPress={timer.skipReading} style={styles.skipBtn}>
            <Text style={styles.skipText}>Skip Reading Time</Text>
          </Pressable>
        )}
      </View>

      <ShiftModeBanner subject={paper.subject} />

      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.tabs}>
        {paper.sections.map((s, idx) => (
          <Pressable key={s.code} onPress={() => setActiveSec(idx)} style={[styles.tab, idx === activeSec && styles.tabActive]}>
            <Text style={[styles.tabText, idx === activeSec && styles.tabTextActive]}>Sec {s.code}</Text>
          </Pressable>
        ))}
      </ScrollView>

      {sec?.questions.map((q, idx) => (
        <View key={q.id} style={styles.qCard}>
          <Text style={styles.qText}>{sec.code}{idx + 1}. {q.text} [{q.marks}m]</Text>
        </View>
      ))}
      {sec?.or_slots.map((slot) => {
        const key = `${sec.code}${slot.slot_number}`;
        return (
          <OrChoiceGroup
            key={key}
            sectionCode={sec.code}
            slot={slot}
            selectedId={orChoice[key] ?? null}
            locked={isReading}
            onChoose={(id) => setOrChoice((prev) => ({ ...prev, [key]: id }))}
          />
        );
      })}

      <Pressable
        disabled={isReading}
        onPress={() => { timer.finishNow(); submitAll(); }}
        style={[styles.submitBtn, isReading && styles.submitDisabled]}
      >
        <Text style={styles.submitText}>{isReading ? 'Locked During Reading Time' : 'Submit Mock Paper'}</Text>
      </Pressable>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 14 },
  banner: { padding: 12, borderRadius: 10, marginBottom: 10 },
  reading: { backgroundColor: COLORS.mediumSoft },
  writing: { backgroundColor: COLORS.primarySoft },
  bannerTitle: { fontSize: 16, fontWeight: '700', color: COLORS.ink },
  bannerSub: { fontSize: 12, color: COLORS.muted, marginTop: 2 },
  skipBtn: { marginTop: 8, alignSelf: 'flex-start', backgroundColor: COLORS.surface, paddingHorizontal: 10, paddingVertical: 5, borderRadius: 6 },
  skipText: { fontSize: 12, fontWeight: '700', color: COLORS.primary },
  tabs: { marginBottom: 10 },
  tab: { paddingHorizontal: 14, paddingVertical: 6, borderRadius: 16, backgroundColor: COLORS.slateSoft, marginRight: 8 },
  tabActive: { backgroundColor: COLORS.primary },
  tabText: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  tabTextActive: { color: COLORS.surface },
  qCard: { backgroundColor: COLORS.surface, padding: 12, borderRadius: 8, marginBottom: 8, borderWidth: 1, borderColor: COLORS.border },
  qText: { fontSize: 14, color: COLORS.ink },
  submitBtn: { backgroundColor: COLORS.low, padding: 14, borderRadius: 10, alignItems: 'center', marginTop: 10 },
  submitDisabled: { backgroundColor: COLORS.border },
  submitText: { fontSize: 14, fontWeight: '700', color: COLORS.surface },
});
