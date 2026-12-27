import React from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { EmptySubjectState } from '@/components/EmptySubjectState';
import { ExamTimer } from '@/components/ExamTimer';
import { useSubject } from '@/context/SubjectContext';
import { COLORS } from '@/theme';

export default function MockExamScreen() {
  const { subjectMeta, bundle, questionsById } = useSubject();
  const mock = bundle.mock_paper_2027;

  if (mock.sections.length === 0) {
    return (
      <View style={styles.emptyWrap}>
        <ExamTimer />
        <EmptySubjectState subjectLabel={subjectMeta.label} />
      </View>
    );
  }

  return (
    <ScrollView style={styles.screen} contentContainerStyle={styles.content}>
      <ExamTimer />
      <View style={styles.banner}>
        <Text style={styles.bannerTitle}>{subjectMeta.label} — Predicted 2027 Mock Paper</Text>
        <Text style={styles.bannerSub}>Max Marks: {mock.total_marks} • Duration: {mock.duration}</Text>
      </View>

      {mock.sections.map((section) => (
        <View key={section.code} style={styles.sectionCard}>
          <View style={styles.sectionHeader}>
            <Text style={styles.sectionTitle}>Section {section.code}: {section.title}</Text>
            <Text style={styles.sectionMarks}>{section.total_marks}m</Text>
          </View>
          {section.questions.map((slot) => {
            const primary = slot.cluster_id !== null ? questionsById[slot.cluster_id] : undefined;
            const alt = slot.or_cluster_id !== null ? questionsById[slot.or_cluster_id] : undefined;
            return (
              <View key={slot.question_no} style={styles.slot}>
                <Text style={styles.qNo}>Q{slot.question_no} [{slot.marks}m]</Text>
                <Text style={styles.qText}>
                  {primary ? primary.text_en || primary.text_hi : 'Unfilled slot (add more PYQs).'}
                </Text>
                {primary?.text_hi && primary.text_en ? <Text style={styles.qHi}>{primary.text_hi}</Text> : null}
                {alt ? (
                  <View style={styles.orBox}>
                    <Text style={styles.orLabel}>OR</Text>
                    <Text style={styles.qText}>{alt.text_en || alt.text_hi}</Text>
                  </View>
                ) : null}
              </View>
            );
          })}
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: COLORS.bg },
  emptyWrap: { flex: 1, backgroundColor: COLORS.bg, padding: 14 },
  content: { padding: 14, paddingBottom: 32 },
  banner: { backgroundColor: COLORS.primarySoft, padding: 12, borderRadius: 10, marginBottom: 14, borderWidth: 1, borderColor: '#93C5FD' },
  bannerTitle: { fontSize: 16, fontWeight: '800', color: COLORS.primary },
  bannerSub: { fontSize: 12, fontWeight: '600', color: COLORS.ink, marginTop: 2 },
  sectionCard: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  sectionHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10, paddingBottom: 8, borderBottomWidth: 1, borderBottomColor: COLORS.bg },
  sectionTitle: { flex: 1, fontSize: 14, fontWeight: '800', color: COLORS.ink, paddingRight: 8 },
  sectionMarks: { fontSize: 13, fontWeight: '800', color: COLORS.primary },
  slot: { paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: COLORS.bg },
  qNo: { fontSize: 12, fontWeight: '800', color: COLORS.primary, marginBottom: 2 },
  qText: { fontSize: 14, lineHeight: 20, color: COLORS.ink, fontWeight: '500' },
  qHi: { fontSize: 13, lineHeight: 19, color: COLORS.muted, marginTop: 3 },
  orBox: { marginTop: 6, paddingTop: 6, borderTopWidth: 1, borderTopColor: COLORS.slateSoft },
  orLabel: { fontSize: 11, fontWeight: '800', color: COLORS.medium, marginBottom: 2 },
});
