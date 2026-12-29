import React, { useEffect, useRef, useState } from 'react';
import { Linking, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StepMarkingRubric, type DiagramRefLike } from '../components/exam/StepMarkingRubric';
import { getReviewAnswerKey, type MockPaper, type MockQuestion } from '../services/mockEngineClient';
import { getApiBaseUrl, getMockPdfUrl } from '../services/ragApiClient';
import { logMistake } from '../stores/mistakeLogStore';
import type { StepMarkingItem } from '../types/v2Upgrades';
import { COLORS } from '../theme';

type MockQuestionWithV2 = MockQuestion & {
  step_marking?: StepMarkingItem[] | null;
  diagram_ref?: string | DiagramRefLike | null;
};

interface MockReviewScreenProps {
  paper: MockPaper;
  selectedAnswers?: Record<string, number>;
}

function SolutionCard({ label, q }: { label: string; q: MockQuestion }) {
  const qv2 = q as MockQuestionWithV2;
  const key = getReviewAnswerKey(q, true);
  const status = key?.verification.status ?? 'not_applicable';
  const badgeStyle =
    status === 'verified' ? styles.verified : status === 'needs_review' ? styles.review : styles.na;
  const badgeText =
    status === 'verified' ? '[सत्यापित]' : status === 'needs_review' ? '[समीक्षा आवश्यक]' : '[सिद्धांत]';

  return (
    <View style={styles.card}>
      <View style={styles.row}>
        <Text style={styles.qLabel}>{label} [{q.marks} अंक]</Text>
        <Text style={[styles.badge, badgeStyle]}>{badgeText}</Text>
      </View>
      <Text style={styles.qText}>{q.text}</Text>
      {key?.steps.map((s) => (
        <Text key={s.step_number} style={styles.step}>
          {s.step_number}. {s.explanation} {s.formula_or_equation ? `(${s.formula_or_equation})` : ''}
        </Text>
      ))}
      <StepMarkingRubric items={qv2.step_marking} diagramRef={qv2.diagram_ref} />
      <Text style={styles.final}>अंतिम उत्तर: {key?.final_answer || 'उत्तर कुंजी उपलब्ध नहीं'}</Text>
    </View>
  );
}

export function MockReviewScreen({ paper, selectedAnswers }: MockReviewScreenProps) {
  const [apiUrl, setApiUrl] = useState('');
  const loggedPaperRef = useRef<string | null>(null);

  useEffect(() => {
    void getApiBaseUrl().then(setApiUrl);
  }, []);

  useEffect(() => {
    if (!selectedAnswers || loggedPaperRef.current === paper.paper_id) return;
    loggedPaperRef.current = paper.paper_id;
    const allQuestions: MockQuestion[] = paper.sections.flatMap((sec) => [
      ...sec.questions,
      ...sec.or_slots.flatMap((slot) => [slot.primary, slot.alternative]),
    ]);
    for (const q of allQuestions) {
      const pickedIdx = selectedAnswers[q.id];
      if (
        typeof pickedIdx === 'number' &&
        typeof q.answer_index === 'number' &&
        pickedIdx !== q.answer_index &&
        Array.isArray(q.options) &&
        q.options[q.answer_index]
      ) {
        void logMistake({
          questionId: q.id,
          subject: paper.subject,
          prompt: q.text,
          options: q.options,
          correctAnswer: q.options[q.answer_index],
          explanation: q.answer_key?.final_answer || undefined,
          source: 'mock',
        });
      }
    }
  }, [paper, selectedAnswers]);

  return (
    <SafeAreaView style={styles.safe} edges={['left', 'right']}>
      <ScrollView style={styles.root} contentContainerStyle={styles.content}>
        <Text style={styles.heading}>उत्तर कुंजी एवं चरणबद्ध हल ({paper.subject})</Text>
        <Text style={styles.sub}>पूर्णांक: {paper.total_marks} • पेपर ID: {paper.paper_id}</Text>
        <View style={styles.znmBanner}>
          <Text style={styles.znmText}>
            कोई नेगेटिव मार्किंग नहीं — हर प्रश्न का प्रयास करें और चरणबद्ध अंक अर्जित करें!
          </Text>
        </View>
        {apiUrl ? (
          <Pressable onPress={() => void Linking.openURL(getMockPdfUrl(apiUrl, paper.paper_id))} style={styles.pdfBtn}>
            <Text style={styles.pdfText}>प्रिंटेबल PDF खोलें (हिन्दी + अंग्रेज़ी)</Text>
          </Pressable>
        ) : null}
        {paper.sections.map((sec) => (
          <View key={sec.code}>
            <Text style={styles.secTitle}>खंड {sec.code}: {sec.title}</Text>
            {sec.questions.map((q, idx) => <SolutionCard key={q.id} label={`${sec.code}${idx + 1}`} q={q} />)}
            {sec.or_slots.map((slot) => (
              <View key={slot.slot_number}>
                <SolutionCard label={`${sec.code}${slot.slot_number} (विकल्प अ)`} q={slot.primary} />
                <SolutionCard label={`${sec.code}${slot.slot_number} (अथवा — विकल्प ब)`} q={slot.alternative} />
              </View>
            ))}
          </View>
        ))}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { paddingHorizontal: 16, paddingVertical: 14, paddingBottom: 32 },
  heading: { fontSize: 18, fontWeight: '700', color: COLORS.ink },
  sub: { fontSize: 12, color: COLORS.muted, marginBottom: 8 },
  znmBanner: { backgroundColor: COLORS.lowSoft, borderRadius: 8, padding: 9, marginBottom: 10, borderLeftWidth: 3, borderLeftColor: COLORS.low },
  znmText: { fontSize: 12, fontWeight: '700', color: COLORS.low },
  pdfBtn: { backgroundColor: COLORS.primary, padding: 10, borderRadius: 8, alignItems: 'center', marginBottom: 12 },
  pdfText: { color: COLORS.surface, fontWeight: '700', fontSize: 13 },
  secTitle: { fontSize: 14, fontWeight: '700', color: COLORS.primary, marginTop: 10, marginBottom: 6 },
  card: { backgroundColor: COLORS.surface, padding: 12, borderRadius: 8, marginBottom: 8, borderWidth: 1, borderColor: COLORS.border },
  row: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 4 },
  qLabel: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  badge: { fontSize: 11, fontWeight: '700', paddingHorizontal: 6, paddingVertical: 1, borderRadius: 4 },
  verified: { backgroundColor: COLORS.lowSoft, color: COLORS.low },
  review: { backgroundColor: COLORS.mediumSoft, color: COLORS.medium },
  na: { backgroundColor: COLORS.slateSoft, color: COLORS.muted },
  qText: { fontSize: 13, color: COLORS.ink, marginBottom: 6 },
  step: { fontSize: 12, color: COLORS.muted, marginBottom: 2 },
  final: { fontSize: 13, fontWeight: '700', color: COLORS.ink, marginTop: 4 },
});
