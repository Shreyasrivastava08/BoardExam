import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import {
  BUNDLED_MOCK_CATALOG,
  BUNDLED_MOCK_REQUIRES,
  STUDY_PACK_SUBJECT_IDS,
  type BundledMockMeta,
} from '@/data/generatedMockRegistry';
import { MockExamScreen } from '@/screens/MockExamScreen';
import { MockReviewScreen } from '@/screens/MockReviewScreen';
import type { MockPaper } from '@/services/mockEngineClient';
import {
  adaptFactoryMockToPaper,
  getCompletedMocks,
  getSavedRagMocks,
  getSeenQuestionIds,
  markMockCompleted,
  recordSeenQuestionIds,
  saveRagMock,
} from '@/services/mockHubStore';
import { getApiBaseUrl } from '@/services/ragApiClient';
import { COLORS } from '@/theme';

const SUBJECT_CHIPS = ['ALL', ...STUDY_PACK_SUBJECT_IDS];
const PROFILE_LABEL: Record<string, string> = {
  pyq_grounded: 'PYQ',
  balanced_rag: 'RAG Mix',
  rag_fresh: 'RAG Fresh',
  high_yield: 'High-Yield',
  challenge: 'Challenge',
};

export default function MockHubTab() {
  const [subject, setSubject] = useState('ALL');
  const [completed, setCompleted] = useState<string[]>([]);
  const [savedRag, setSavedRag] = useState<MockPaper[]>([]);
  const [activePaper, setActivePaper] = useState<MockPaper | null>(null);
  const [reviewPaper, setReviewPaper] = useState<MockPaper | null>(null);
  const [statusMsg, setStatusMsg] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    void getCompletedMocks().then(setCompleted);
    void getSavedRagMocks().then(setSavedRag);
  }, []);

  const visibleBundled = useMemo(
    () => (subject === 'ALL' ? BUNDLED_MOCK_CATALOG : BUNDLED_MOCK_CATALOG.filter((m) => m.subject === subject)),
    [subject]
  );
  const visibleSaved = useMemo(
    () => (subject === 'ALL' ? savedRag : savedRag.filter((m) => m.subject === subject)),
    [subject, savedRag]
  );

  const openBundled = (meta: BundledMockMeta) => {
    const loader = BUNDLED_MOCK_REQUIRES[meta.mock_id];
    if (!loader) return;
    setActivePaper(adaptFactoryMockToPaper(loader() as Record<string, unknown>));
  };

  const handleGenerateOne = async () => {
    const target = subject === 'ALL' ? '151-Physics' : subject;
    setBusy(true);
    setStatusMsg('Contacting Render backend (free tier may take ~50s to wake)...');
    try {
      const base = await getApiBaseUrl();
      const excl = await getSeenQuestionIds(target);
      const res = await fetch(`${base}/api/v1/mocks/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subject: target, mode: 'full', profile: 'balanced_rag', exclude_question_ids: excl }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const paper = adaptFactoryMockToPaper((await res.json()) as Record<string, unknown>);
      await saveRagMock(paper);
      const qIds = paper.sections.flatMap((s) => [
        ...s.questions.map((q) => q.id),
        ...s.or_slots.flatMap((sl) => [sl.primary.id, sl.alternative.id]),
      ]);
      await recordSeenQuestionIds(target, qIds);
      setSavedRag(await getSavedRagMocks());
      setStatusMsg(`Saved fresh mock: ${paper.paper_id}`);
    } catch {
      setStatusMsg('Offline or backend waking up. Retry shortly or use bundled mocks below.');
    } finally {
      setBusy(false);
    }
  };

  const handleSubmit = async (paper: MockPaper) => {
    setCompleted(await markMockCompleted(paper.paper_id));
    setActivePaper(null);
    setReviewPaper(paper);
  };

  if (activePaper) {
    return (
      <SafeAreaView style={styles.safe} edges={['left', 'right']}>
        <Pressable onPress={() => setActivePaper(null)} style={styles.backBtn}>
          <Text style={styles.backText}>← Back to Mock Hub</Text>
        </Pressable>
        <MockExamScreen paper={activePaper} onSubmitPaper={(p) => void handleSubmit(p)} />
      </SafeAreaView>
    );
  }

  if (reviewPaper) {
    return (
      <SafeAreaView style={styles.safe} edges={['left', 'right']}>
        <Pressable onPress={() => setReviewPaper(null)} style={styles.backBtn}>
          <Text style={styles.backText}>← Back to Mock Hub</Text>
        </Pressable>
        <MockReviewScreen paper={reviewPaper} />
      </SafeAreaView>
    );
  }

  const labelFor = (id: string) => (id === 'ALL' ? 'All' : id.replace(/^\d+-/, ''));

  return (
    <SafeAreaView style={styles.safe} edges={['left', 'right']}>
      <ScrollView style={styles.screen} contentContainerStyle={styles.content}>
        <Text style={styles.heading}>Multi-Subject Mock Hub</Text>
        <Text style={styles.sub}>{BUNDLED_MOCK_CATALOG.length} Offline Bundled + {savedRag.length} Fresh RAG Mocks</Text>

        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
          {SUBJECT_CHIPS.map((id) => (
            <Pressable key={id} onPress={() => setSubject(id)} style={[styles.chip, subject === id && styles.chipActive]}>
              <Text style={[styles.chipText, subject === id && styles.chipTextActive]}>{labelFor(id)}</Text>
            </Pressable>
          ))}
        </ScrollView>

        <Pressable disabled={busy} onPress={() => void handleGenerateOne()} style={styles.genBtn}>
          <Text style={styles.genBtnText}>
            {busy ? 'Generating...' : `Generate Fresh RAG Mock (${labelFor(subject === 'ALL' ? '151-Physics' : subject)})`}
          </Text>
        </Pressable>
        {statusMsg ? <Text style={styles.status}>{statusMsg}</Text> : null}

        {visibleSaved.map((paper) => (
          <Pressable key={paper.paper_id} onPress={() => setActivePaper(paper)} style={styles.card}>
            <Text style={styles.cardTitle}>{paper.subject} — {paper.paper_id}</Text>
            <Text style={styles.cardMeta}>{paper.total_marks}m • 3h 15m • Fresh RAG {completed.includes(paper.paper_id) ? '• Done' : ''}</Text>
          </Pressable>
        ))}

        {visibleBundled.map((m) => (
          <Pressable key={m.mock_id} onPress={() => openBundled(m)} style={styles.card}>
            <View style={styles.row}>
              <Text style={styles.cardTitle}>{m.title}</Text>
              <Text style={styles.badge}>{PROFILE_LABEL[m.profile] ?? m.profile}</Text>
            </View>
            <Text style={styles.cardMeta}>
              {m.total_marks}m • 3h 15m • Offline Ready {completed.includes(m.mock_id) ? '• ✅ Done' : ''}
            </Text>
          </Pressable>
        ))}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  screen: { flex: 1, backgroundColor: COLORS.bg },
  content: { paddingHorizontal: 16, paddingVertical: 14, paddingBottom: 32 },
  heading: { fontSize: 18, fontWeight: '800', color: COLORS.ink },
  sub: { fontSize: 12, color: COLORS.muted, marginBottom: 10 },
  chips: { marginBottom: 10 },
  chip: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 16, backgroundColor: COLORS.slateSoft, marginRight: 8 },
  chipActive: { backgroundColor: COLORS.primary },
  chipText: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  chipTextActive: { color: COLORS.surface },
  genBtn: { backgroundColor: COLORS.primary, padding: 12, borderRadius: 10, alignItems: 'center', marginBottom: 8 },
  genBtnText: { color: COLORS.surface, fontWeight: '700', fontSize: 13 },
  status: { fontSize: 12, color: COLORS.medium, marginBottom: 10 },
  card: { backgroundColor: COLORS.surface, padding: 13, borderRadius: 10, marginBottom: 8, borderWidth: 1, borderColor: COLORS.border },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  cardTitle: { flex: 1, fontSize: 14, fontWeight: '700', color: COLORS.ink },
  badge: { fontSize: 10, fontWeight: '700', color: COLORS.primary, backgroundColor: COLORS.primarySoft, paddingHorizontal: 7, paddingVertical: 2, borderRadius: 999 },
  cardMeta: { fontSize: 12, color: COLORS.muted, marginTop: 3 },
  backBtn: { padding: 10, backgroundColor: COLORS.surface, borderBottomWidth: 1, borderBottomColor: COLORS.border },
  backText: { fontSize: 13, fontWeight: '700', color: COLORS.primary },
});
