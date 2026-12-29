import React, { useEffect, useState } from 'react';
import { Linking, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { getReviewAnswerKey, type MockPaper, type MockQuestion } from '../services/mockEngineClient';
import { getApiBaseUrl, getMockPdfUrl } from '../services/ragApiClient';
import { COLORS } from '../theme';

interface MockReviewScreenProps {
  paper: MockPaper;
}

function SolutionCard({ label, q }: { label: string; q: MockQuestion }) {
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
      <Text style={styles.final}>अंतिम उत्तर: {key?.final_answer || 'उत्तर कुंजी उपलब्ध नहीं'}</Text>
    </View>
  );
}

export function MockReviewScreen({ paper }: MockReviewScreenProps) {
  const [apiUrl, setApiUrl] = useState('');

  useEffect(() => {
    void getApiBaseUrl().then(setApiUrl);
  }, []);

  return (
    <SafeAreaView style={styles.safe} edges={['left', 'right']}>
      <ScrollView style={styles.root} contentContainerStyle={styles.content}>
        <Text style={styles.heading}>उत्तर कुंजी एवं चरणबद्ध हल ({paper.subject})</Text>
        <Text style={styles.sub}>पूर्णांक: {paper.total_marks} • पेपर ID: {paper.paper_id}</Text>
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
  sub: { fontSize: 12, color: COLORS.muted, marginBottom: 10 },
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
