import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import type { StepMarkingItem } from '@/types/v2Upgrades';
import { COLORS } from '@/theme';

export interface DiagramRefLike {
  label?: string;
  description?: string;
  asset?: string;
}

interface StepMarkingRubricProps {
  items?: StepMarkingItem[] | null;
  diagramRef?: string | DiagramRefLike | null;
}

export function StepMarkingRubric({ items, diagramRef }: StepMarkingRubricProps) {
  const hasSteps = Array.isArray(items) && items.length > 0;
  const diagramText =
    typeof diagramRef === 'string'
      ? diagramRef
      : diagramRef?.description || diagramRef?.label || diagramRef?.asset || '';

  if (!hasSteps && !diagramText) return null;

  return (
    <View style={styles.container}>
      {hasSteps && (
        <View style={styles.rubricBox}>
          <Text style={styles.heading}>चरणबद्ध अंक विभाजन (Step Marking)</Text>
          {items.map((item, idx) => (
            <View key={`${idx}-${item.step}`} style={styles.row}>
              <Text style={styles.stepText}>{idx + 1}. {item.step}</Text>
              <Text style={styles.marksPill}>+{item.marks}</Text>
            </View>
          ))}
        </View>
      )}
      {diagramText ? (
        <View style={styles.diagramBox}>
          <Text style={styles.diagramTitle}>आरेख संदर्भ (Diagram)</Text>
          <Text style={styles.diagramBody}>{diagramText}</Text>
        </View>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { gap: 6, marginTop: 6 },
  rubricBox: { backgroundColor: COLORS.primarySoft, borderRadius: 8, padding: 8, gap: 4 },
  heading: { fontSize: 11, fontWeight: '800', color: COLORS.primary, marginBottom: 2 },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 },
  stepText: { flex: 1, fontSize: 12, color: COLORS.ink },
  marksPill: { fontSize: 11, fontWeight: '800', color: COLORS.low, backgroundColor: COLORS.lowSoft, paddingHorizontal: 6, paddingVertical: 1, borderRadius: 6 },
  diagramBox: { backgroundColor: COLORS.mediumSoft, borderRadius: 8, padding: 8, borderLeftWidth: 3, borderLeftColor: COLORS.medium },
  diagramTitle: { fontSize: 11, fontWeight: '800', color: COLORS.medium, marginBottom: 2 },
  diagramBody: { fontSize: 12, color: COLORS.ink },
});
