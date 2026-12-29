import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { computeOverallReadiness, computeSubjectReadiness } from '@/services/readinessCalc';
import { getPracticalScores } from '@/stores/practicalChecklistStore';
import { COLORS } from '@/theme';

interface ReadinessCardProps {
  subjectId: string;
  masteredCount: number;
  totalQuestions: number;
}

export function ReadinessCard({ subjectId, masteredCount, totalQuestions }: ReadinessCardProps) {
  const [practicalScores, setPracticalScores] = useState<Record<string, number>>({});

  useEffect(() => {
    let active = true;
    void getPracticalScores().then((scores) => {
      if (active) setPracticalScores(scores);
    });
    return () => {
      active = false;
    };
  }, [subjectId]);

  const base = computeSubjectReadiness(subjectId, 0, practicalScores[subjectId] ?? 0);
  const ratio = totalQuestions > 0 ? masteredCount / totalQuestions : 0;
  const estTheory = Math.round(base.theoryMax * ratio);
  const summary = computeSubjectReadiness(subjectId, estTheory, practicalScores[subjectId] ?? 0);
  const overall = computeOverallReadiness([
    { subject: subjectId, theoryMarks: estTheory, practicalMarks: practicalScores[subjectId] ?? 0 },
  ]);

  const hasPractical = summary.practicalMax > 0;
  const passText = hasPractical
    ? `${summary.passTheory}/${summary.theoryMax} + ${summary.passPractical}/${summary.practicalMax}`
    : `${summary.passTheory}/${summary.theoryMax}`;
  const pctClamped = Math.min(100, Math.max(0, Math.round(summary.totalPct)));

  return (
    <View style={styles.card}>
      <View style={styles.header}>
        <Text style={styles.title}>UPMSP तैयारी लक्ष्य</Text>
        <Text style={[styles.badge, summary.isDistinction ? styles.distBadge : summary.isPassing ? styles.passBadge : styles.workBadge]}>
          {summary.isDistinction ? '75%+ डिस्टिंक्शन' : summary.isPassing ? 'उत्तीर्ण स्तर' : 'लक्ष्य बाकी'}
        </Text>
      </View>

      <View style={styles.thresholdRow}>
        <Text style={styles.thresholdLabel}>न्यूनतम उत्तीर्णांक:</Text>
        <Text style={styles.thresholdValue}>{passText}</Text>
      </View>

      <View style={styles.barHeader}>
        <Text style={styles.barLabel}>
          अनुमानित कुल: {summary.theoryMarks + summary.practicalMarks}/{summary.theoryMax + summary.practicalMax} ({summary.totalPct}%)
        </Text>
        <Text style={styles.barTarget}>लक्ष्य: {overall.distinctionTargetPct}%+</Text>
      </View>
      <View style={styles.track}>
        <View style={[styles.fill, { width: `${pctClamped}%`, backgroundColor: summary.isDistinction ? COLORS.low : COLORS.primary }]} />
        <View style={styles.marker75} />
      </View>

      <View style={styles.chipRow}>
        <View style={styles.windowChip}>
          <Text style={styles.windowText}>प्रैक्टिकल: 11–28 जन 2027</Text>
        </View>
        <View style={styles.windowChip}>
          <Text style={styles.windowText}>थ्योरी: 5–24 फ़र 2027</Text>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, padding: 14, borderRadius: 12, borderWidth: 1, borderColor: COLORS.border, gap: 8 },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  title: { fontSize: 15, fontWeight: '800', color: COLORS.ink },
  badge: { fontSize: 11, fontWeight: '700', paddingHorizontal: 8, paddingVertical: 2, borderRadius: 999 },
  distBadge: { backgroundColor: COLORS.lowSoft, color: COLORS.low },
  passBadge: { backgroundColor: COLORS.primarySoft, color: COLORS.primary },
  workBadge: { backgroundColor: COLORS.mediumSoft, color: COLORS.medium },
  thresholdRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  thresholdLabel: { fontSize: 12, color: COLORS.muted, fontWeight: '600' },
  thresholdValue: { fontSize: 12, color: COLORS.ink, fontWeight: '800' },
  barHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  barLabel: { fontSize: 11, fontWeight: '700', color: COLORS.ink },
  barTarget: { fontSize: 11, fontWeight: '700', color: COLORS.low },
  track: { height: 10, borderRadius: 999, backgroundColor: COLORS.slateSoft, overflow: 'hidden', position: 'relative' },
  fill: { height: '100%', borderRadius: 999 },
  marker75: { position: 'absolute', left: '75%', top: 0, bottom: 0, width: 2, backgroundColor: COLORS.low },
  chipRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 2 },
  windowChip: { backgroundColor: COLORS.primarySoft, paddingHorizontal: 8, paddingVertical: 4, borderRadius: 8 },
  windowText: { fontSize: 11, fontWeight: '700', color: COLORS.primary },
});
