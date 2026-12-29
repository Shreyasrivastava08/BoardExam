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
const SUBJECT_HI: Record<string, string> = {
  ALL: 'सभी',
  '151-Physics': 'भौतिक विज्ञान',
  '152-Chemistry': 'रसायन विज्ञान',
  '153-Biology': 'जीव विज्ञान',
  '131-Math': 'गणित',
  '117-English': 'अंग्रेज़ी',
  '101-Hindi': 'हिन्दी',
};
const PROFILE_HI: Record<string, string> = {
  pyq_grounded: 'PYQ आधारित',
  balanced_rag: 'PYQ + RAG',
  rag_fresh: 'नए RAG प्रश्न',
  high_yield: 'सर्वाधिक दोहराए गए',
  challenge: 'कठिन स्तर',
  ncert_concept: 'संकल्पना विशेष',
  numerical_grammar: 'संख्यात्मक / व्याकरण',
  diagram_equation: 'आरेख / समीकरण',
  mixed_revision: 'संपूर्ण पुनरावृत्ति',
  grand_final: 'फ़ाइनल मॉडल पेपर',
};

export default function MockHubTab() {
  const [subject, setSubject] = useState('ALL');
  const [completed, setCompleted] = useState<string[]>([]);
  const [savedRag, setSavedRag] = useState<MockPaper[]>([]);
  const [activePaper, setActivePaper] = useState<MockPaper | null>(null);
  const [reviewPaper, setReviewPaper] = useState<MockPaper | null>(null);
  const [reviewAnswers, setReviewAnswers] = useState<Record<string, number> | undefined>(undefined);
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

  const loadBundledPaper = (meta: BundledMockMeta): MockPaper | null => {
    const loader = BUNDLED_MOCK_REQUIRES[meta.mock_id];
    return loader ? adaptFactoryMockToPaper(loader() as Record<string, unknown>) : null;
  };

  const handleGenerateOne = async () => {
    const target = subject === 'ALL' ? '151-Physics' : subject;
    setBusy(true);
    setStatusMsg('सर्वर से नया मॉक पेपर बन रहा है (Render शुरू होने में ~50 सेकंड लग सकते हैं)...');
    try {
      const base = await getApiBaseUrl();
      const excl = await getSeenQuestionIds(target);
      const res = await fetch(`${base}/api/v1/mocks/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subject: target, mode: 'full', profile: 'balanced_rag', language: 'hi', target_marks: 70, exclude_question_ids: excl }),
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
      setStatusMsg(`नया मॉक सहेजा गया: ${paper.paper_id}`);
    } catch {
      setStatusMsg('इंटरनेट बंद है या सर्वर शुरू हो रहा है। कृपया नीचे दिए गए ऑफ़लाइन मॉक हल करें।');
    } finally {
      setBusy(false);
    }
  };

  const handleGenerateAll = async () => {
    setBusy(true);
    setStatusMsg('सभी 6 विषयों के लिए 1-1 नया RAG मॉक बनाया जा रहा है...');
    try {
      const base = await getApiBaseUrl();
      const res = await fetch(`${base}/api/v1/mocks/generate-batch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subjects: 'all', count_per_subject: 1, language: 'hi', target_marks: 70 }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const { job_id } = (await res.json()) as { job_id: string };
      const poll = await fetch(`${base}/api/v1/mocks/jobs/${job_id}`);
      if (poll.ok) {
        const data = (await poll.json()) as { results?: Record<string, Array<Record<string, unknown>>> };
        for (const list of Object.values(data.results || {})) {
          for (const raw of list) {
            await saveRagMock(adaptFactoryMockToPaper(raw));
          }
        }
        setSavedRag(await getSavedRagMocks());
        setStatusMsg('सभी 6 विषयों के नए RAG मॉक सहेज लिए गए हैं!');
      }
    } catch {
      setStatusMsg('सर्वर उपलब्ध नहीं है। कृपया ऑफ़लाइन मॉक का उपयोग करें।');
    } finally {
      setBusy(false);
    }
  };

  const handleSubmit = async (
    paper: MockPaper,
    _selectedOrIds?: Record<string, string>,
    selectedAnswers?: Record<string, number>
  ) => {
    setCompleted(await markMockCompleted(paper.paper_id));
    setActivePaper(null);
    setReviewAnswers(selectedAnswers);
    setReviewPaper(paper);
  };

  if (activePaper) {
    return (
      <SafeAreaView style={styles.safe} edges={['left', 'right']}>
        <Pressable onPress={() => setActivePaper(null)} style={styles.backBtn}>
          <Text style={styles.backText}>← मॉक हब पर वापस जाएँ</Text>
        </Pressable>
        <MockExamScreen
          paper={activePaper}
          onSubmitPaper={(p, orIds, answers) => void handleSubmit(p, orIds, answers)}
        />
      </SafeAreaView>
    );
  }

  if (reviewPaper) {
    return (
      <SafeAreaView style={styles.safe} edges={['left', 'right']}>
        <Pressable onPress={() => setReviewPaper(null)} style={styles.backBtn}>
          <Text style={styles.backText}>← मॉक हब पर वापस जाएँ</Text>
        </Pressable>
        <MockReviewScreen paper={reviewPaper} selectedAnswers={reviewAnswers} />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe} edges={['left', 'right']}>
      <ScrollView style={styles.screen} contentContainerStyle={styles.content}>
        <Text style={styles.heading}>मॉक पेपर हब (सभी 6 विषय)</Text>
        <Text style={styles.sub}>{BUNDLED_MOCK_CATALOG.length} ऑफ़लाइन मॉक + {savedRag.length} नए RAG मॉक उपलब्ध</Text>

        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
          {SUBJECT_CHIPS.map((id) => (
            <Pressable key={id} onPress={() => setSubject(id)} style={[styles.chip, subject === id && styles.chipActive]}>
              <Text style={[styles.chipText, subject === id && styles.chipTextActive]}>{SUBJECT_HI[id] ?? id}</Text>
            </Pressable>
          ))}
        </ScrollView>

        <Pressable disabled={busy} onPress={() => void handleGenerateOne()} style={styles.genBtn}>
          <Text style={styles.genBtnText}>
            {busy ? 'मॉक बन रहा है...' : `नया RAG मॉक बनाएँ (${SUBJECT_HI[subject === 'ALL' ? '151-Physics' : subject]})`}
          </Text>
        </Pressable>
        <Pressable disabled={busy} onPress={() => void handleGenerateAll()} style={styles.genAllBtn}>
          <Text style={styles.genBtnText}>सभी 6 विषयों के 1-1 नए मॉक बनाएँ</Text>
        </Pressable>
        {statusMsg ? <Text style={styles.status}>{statusMsg}</Text> : null}

        {visibleSaved.map((paper) => (
          <View key={paper.paper_id} style={styles.card}>
            <Text style={styles.cardTitle}>{SUBJECT_HI[paper.subject] ?? paper.subject} — {paper.paper_id}</Text>
            <Text style={styles.cardMeta}>{paper.total_marks} अंक • 3 घं 15 मि • नया RAG {completed.includes(paper.paper_id) ? '• ✅ पूर्ण' : ''}</Text>
            <View style={styles.btnRow}>
              <Pressable onPress={() => setActivePaper(paper)} style={styles.startBtn}><Text style={styles.startText}>पेपर शुरू करें</Text></Pressable>
              <Pressable onPress={() => setReviewPaper(paper)} style={styles.ansBtn}><Text style={styles.ansText}>उत्तर कुंजी देखें</Text></Pressable>
            </View>
          </View>
        ))}

        {visibleBundled.map((m) => (
          <View key={m.mock_id} style={styles.card}>
            <View style={styles.row}>
              <Text style={styles.cardTitle}>{SUBJECT_HI[m.subject] ?? m.subject} — मॉक {m.mock_id.slice(-2)}</Text>
              <Text style={styles.badge}>{PROFILE_HI[m.profile] ?? m.profile}</Text>
            </View>
            <Text style={styles.cardMeta}>
              {m.total_marks} अंक • 3 घं 15 मि • {m.blueprint_mode === 'official_70' ? 'बोर्ड पैटर्न (70)' : 'प्रैक्टिस पैटर्न (70)'} • ऑफ़लाइन {completed.includes(m.mock_id) ? '• ✅ पूर्ण' : ''}
            </Text>
            <View style={styles.btnRow}>
              <Pressable onPress={() => { const p = loadBundledPaper(m); if (p) setActivePaper(p); }} style={styles.startBtn}>
                <Text style={styles.startText}>पेपर शुरू करें</Text>
              </Pressable>
              <Pressable onPress={() => { const p = loadBundledPaper(m); if (p) setReviewPaper(p); }} style={styles.ansBtn}>
                <Text style={styles.ansText}>उत्तर कुंजी देखें</Text>
              </Pressable>
            </View>
          </View>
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
  genBtn: { backgroundColor: COLORS.primary, padding: 11, borderRadius: 10, alignItems: 'center', marginBottom: 6 },
  genAllBtn: { backgroundColor: COLORS.low, padding: 10, borderRadius: 10, alignItems: 'center', marginBottom: 8 },
  genBtnText: { color: COLORS.surface, fontWeight: '700', fontSize: 13 },
  status: { fontSize: 12, color: COLORS.medium, marginBottom: 10 },
  card: { backgroundColor: COLORS.surface, padding: 13, borderRadius: 10, marginBottom: 8, borderWidth: 1, borderColor: COLORS.border },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  cardTitle: { flex: 1, fontSize: 14, fontWeight: '700', color: COLORS.ink },
  badge: { fontSize: 10, fontWeight: '700', color: COLORS.primary, backgroundColor: COLORS.primarySoft, paddingHorizontal: 7, paddingVertical: 2, borderRadius: 999 },
  cardMeta: { fontSize: 12, color: COLORS.muted, marginTop: 3, marginBottom: 8 },
  btnRow: { flexDirection: 'row', gap: 8 },
  startBtn: { flex: 1, backgroundColor: COLORS.primary, paddingVertical: 8, borderRadius: 8, alignItems: 'center' },
  startText: { color: COLORS.surface, fontSize: 12, fontWeight: '700' },
  ansBtn: { flex: 1, backgroundColor: COLORS.lowSoft, paddingVertical: 8, borderRadius: 8, alignItems: 'center' },
  ansText: { color: COLORS.low, fontSize: 12, fontWeight: '700' },
  backBtn: { padding: 10, backgroundColor: COLORS.surface, borderBottomWidth: 1, borderBottomColor: COLORS.border },
  backText: { fontSize: 13, fontWeight: '700', color: COLORS.primary },
});
