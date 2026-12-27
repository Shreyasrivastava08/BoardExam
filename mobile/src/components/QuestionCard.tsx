import React, { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { COLORS, STATUS_STYLE, TIER_STYLE } from '../theme';
import type { QuestionItem, RevisionStatus } from '../types';

interface QuestionCardProps {
  question: QuestionItem;
  status: RevisionStatus;
  onCycleStatus: () => void;
}

export function QuestionCard({ question, status, onCycleStatus }: QuestionCardProps) {
  const [lang, setLang] = useState<'EN' | 'HI'>('EN');
  const tier = TIER_STYLE[question.probability_tier];
  const st = STATUS_STYLE[status];
  const body = lang === 'EN' ? question.text_en || question.text_hi : question.text_hi || question.text_en;

  return (
    <View style={styles.card}>
      <View style={styles.topRow}>
        <Text style={styles.chapter} numberOfLines={1}>{question.chapter}</Text>
        <View style={[styles.badge, { backgroundColor: tier.bg }]}>
          <Text style={[styles.badgeText, { color: tier.fg }]}>
            {question.probability_tier} {question.probability_score.toFixed(0)}
          </Text>
        </View>
      </View>

      <Text style={styles.questionText}>{body}</Text>

      <View style={styles.metaRow}>
        <Text style={styles.meta}>x{question.repeat_count}</Text>
        <Text style={styles.meta}>{question.marks ?? '?'}m</Text>
        <Text style={styles.meta}>{question.bloom_level}</Text>
        {question.is_synthetic ? <Text style={styles.synTag}>Draft</Text> : null}
      </View>

      <View style={styles.actions}>
        <Pressable onPress={() => setLang(lang === 'EN' ? 'HI' : 'EN')} style={styles.langBtn}>
          <Text style={styles.langText}>{lang === 'EN' ? 'हिन्दी देखें' : 'Show English'}</Text>
        </Pressable>
        <Pressable onPress={onCycleStatus} style={[styles.statusBtn, { backgroundColor: st.bg }]}>
          <Text style={[styles.statusText, { color: st.fg }]}>{status}</Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  topRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 8 },
  chapter: { flex: 1, fontSize: 12, fontWeight: '700', color: COLORS.primary },
  badge: { paddingHorizontal: 8, paddingVertical: 3, borderRadius: 999 },
  badgeText: { fontSize: 11, fontWeight: '800' },
  questionText: { fontSize: 15, lineHeight: 22, color: COLORS.ink, fontWeight: '500', marginBottom: 10 },
  metaRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 10 },
  meta: { fontSize: 11, fontWeight: '700', color: COLORS.muted, backgroundColor: COLORS.slateSoft, paddingHorizontal: 8, paddingVertical: 3, borderRadius: 6 },
  synTag: { fontSize: 11, fontWeight: '700', color: COLORS.primary, backgroundColor: COLORS.primarySoft, paddingHorizontal: 8, paddingVertical: 3, borderRadius: 6 },
  actions: { flexDirection: 'row', justifyContent: 'space-between', gap: 8 },
  langBtn: { paddingHorizontal: 12, paddingVertical: 8, borderRadius: 8, borderWidth: 1, borderColor: COLORS.border, backgroundColor: COLORS.bg },
  langText: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  statusBtn: { flex: 1, alignItems: 'center', paddingVertical: 8, borderRadius: 8 },
  statusText: { fontSize: 12, fontWeight: '800' },
});
