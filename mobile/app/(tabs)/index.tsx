import React, { useEffect } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { EmptySubjectState } from '@/components/EmptySubjectState';
import { BackendStatusPill } from '@/components/home/BackendStatusPill';
import { ReadinessCard } from '@/components/home/ReadinessCard';
import { StatCard } from '@/components/StatCard';
import { SubjectSwitcher } from '@/components/SubjectSwitcher';
import { useRevision } from '@/context/RevisionContext';
import { useSubject } from '@/context/SubjectContext';
import { warmupBackend } from '@/services/backendWarmup';
import type { SubjectSlug } from '@/types';
import { COLORS } from '@/theme';

const SUBJECT_ID_MAP: Record<SubjectSlug, string> = {
  physics: '151-Physics',
  chemistry: '152-Chemistry',
  biology: '153-Biology',
  maths: '131-Math',
  english: '117-English',
  hindi: '101-Hindi',
};

export default function DashboardScreen() {
  const { activeSlug, subjectMeta, bundle, setActiveSubject } = useSubject();
  const { getMasteredCount } = useRevision();
  const total = bundle.questions.length;
  const mastered = getMasteredCount(activeSlug);
  const maxMarks = bundle.metadata.max_marks ?? bundle.mock_paper_2027.total_marks ?? subjectMeta.defaultMarks;
  const high = bundle.questions.filter((q) => q.probability_tier === 'High').length;
  const medium = bundle.questions.filter((q) => q.probability_tier === 'Medium').length;
  const low = bundle.questions.filter((q) => q.probability_tier === 'Low').length;
  const pct = total > 0 ? Math.round((mastered / total) * 100) : 0;

  useEffect(() => {
    void warmupBackend();
  }, []);

  return (
    <ScrollView style={styles.screen} contentContainerStyle={styles.content}>
      <SubjectSwitcher active={activeSlug} onSelect={setActiveSubject} />

      <View style={styles.hero}>
        <View style={styles.heroTopRow}>
          <Text style={styles.kicker}>UP BOARD {bundle.metadata.target_year} • CODE {subjectMeta.code}</Text>
          <Text style={styles.buildBadge}>RAG v2.2.0 · हिन्दी</Text>
        </View>
        <Text style={styles.title}>Class 12 {subjectMeta.label}</Text>
        <Text style={styles.subtitle}>{maxMarks} Theory Marks • {bundle.mock_paper_2027.duration}</Text>
        <View style={styles.heroFooter}>
          <Text style={styles.meta}>
            {bundle.metadata.total_papers_analyzed} papers analyzed • {total} clustered questions
          </Text>
          <BackendStatusPill />
        </View>
      </View>

      <ReadinessCard
        subjectId={SUBJECT_ID_MAP[activeSlug]}
        masteredCount={mastered}
        totalQuestions={total}
      />

      {total === 0 ? (
        <EmptySubjectState subjectLabel={subjectMeta.label} />
      ) : (
        <>
          <View style={styles.card}>
            <View style={styles.progressHeader}>
              <Text style={styles.sectionTitle}>Revision Progress</Text>
              <Text style={styles.progressText}>{mastered} / {total} Mastered ({pct}%)</Text>
            </View>
            <View style={styles.track}><View style={[styles.fill, { width: `${pct}%` }]} /></View>
          </View>

          <Text style={styles.sectionTitle}>Probability Breakdown</Text>
          <View style={styles.grid}>
            <StatCard label="High" value={high} accent={COLORS.high} bg={COLORS.highSoft} />
            <StatCard label="Medium" value={medium} accent={COLORS.medium} bg={COLORS.mediumSoft} />
            <StatCard label="Low" value={low} accent={COLORS.low} bg={COLORS.lowSoft} />
          </View>

          <Text style={styles.sectionTitle}>Unit Weightage ({maxMarks} Marks)</Text>
          <View style={styles.card}>
            {bundle.chapters.map((ch) => (
              <View key={ch.name} style={styles.chapterRow}>
                <Text style={styles.chapterName} numberOfLines={1}>{ch.name}</Text>
                <Text style={styles.chapterMeta}>{ch.weightage}m • {ch.high_prob_count} High</Text>
              </View>
            ))}
          </View>
        </>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 16, paddingBottom: 32, gap: 14 },
  hero: { backgroundColor: COLORS.primary, padding: 18, borderRadius: 16 },
  heroTopRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  buildBadge: { fontSize: 10, fontWeight: '800', color: COLORS.primary, backgroundColor: '#DBEAFE', paddingHorizontal: 8, paddingVertical: 2, borderRadius: 999 },
  kicker: { fontSize: 11, fontWeight: '800', color: '#BFDBFE', letterSpacing: 0.8 },
  title: { fontSize: 26, fontWeight: '800', color: '#FFFFFF', marginTop: 4 },
  subtitle: { fontSize: 14, fontWeight: '600', color: '#E0E7FF', marginTop: 4 },
  heroFooter: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginTop: 8 },
  meta: { fontSize: 12, color: '#BFDBFE' },
  card: { backgroundColor: COLORS.surface, padding: 14, borderRadius: 12, borderWidth: 1, borderColor: COLORS.border },
  sectionTitle: { fontSize: 15, fontWeight: '800', color: COLORS.ink },
  progressHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 },
  progressText: { fontSize: 12, fontWeight: '700', color: COLORS.primary },
  track: { height: 10, borderRadius: 999, backgroundColor: COLORS.slateSoft, overflow: 'hidden' },
  fill: { height: '100%', backgroundColor: COLORS.low, borderRadius: 999 },
  grid: { flexDirection: 'row', gap: 10 },
  chapterRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: COLORS.bg },
  chapterName: { flex: 1, fontSize: 13, fontWeight: '600', color: COLORS.ink, paddingRight: 8 },
  chapterMeta: { fontSize: 12, fontWeight: '700', color: COLORS.muted },
});
