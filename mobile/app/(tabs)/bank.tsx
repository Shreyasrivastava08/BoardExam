import React, { useMemo, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HighYieldResourcesStrip } from '@/components/bank/HighYieldResourcesStrip';
import { useSubject } from '@/context/SubjectContext';
import { getBundledPack } from '@/services/offlinePackStore';
import { COLORS } from '@/theme';

const SLUG_TO_PACK_ID: Record<string, string> = {
  physics: '151-Physics',
  chemistry: '152-Chemistry',
  biology: '153-Biology',
  maths: '131-Math',
  english: '117-English',
  hindi: '101-Hindi',
};

export default function QuestionBankScreen() {
  const { activeSlug, subjectMeta } = useSubject();
  const packId = SLUG_TO_PACK_ID[activeSlug] ?? '151-Physics';
  const pack = useMemo(() => getBundledPack(packId), [packId]);
  const [openIds, setOpenIds] = useState<Record<string, boolean>>({});
  const items = pack.descriptive ?? [];

  const toggle = (id: string) => setOpenIds((p) => ({ ...p, [id]: !p[id] }));

  return (
    <SafeAreaView style={styles.safe} edges={['left', 'right']}>
      <ScrollView style={styles.screen} contentContainerStyle={styles.list}>
        <Text style={styles.heading}>{subjectMeta.label} — Solved Q&amp;A Bank</Text>
        <Text style={styles.sub}>{items.length} Short/Long questions • {pack.mcqs.length} MCQs in Study → Drill</Text>
        <HighYieldResourcesStrip subject={activeSlug} />
        {items.map((q, idx) => {
          const open = !!openIds[q.id];
          return (
            <View key={q.id} style={styles.card}>
              <Text style={styles.meta}>Q{idx + 1} • {q.unit} • [{q.marks}m]</Text>
              <Text style={styles.qText}>{q.question}</Text>
              <Pressable onPress={() => toggle(q.id)} style={styles.btn}>
                <Text style={styles.btnText}>{open ? 'Hide Answer & Solution' : 'Show Answer & Solution'}</Text>
              </Pressable>
              {open && (
                <View style={styles.solBox}>
                  <Text style={styles.ans}>Answer: {q.correct_answer}</Text>
                  {q.solution_steps.map((s, i) => (
                    <Text key={i} style={styles.step}>{i + 1}. {s}</Text>
                  ))}
                  {q.quick_tip ? <Text style={styles.tip}>Tip: {q.quick_tip}</Text> : null}
                </View>
              )}
            </View>
          );
        })}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  screen: { flex: 1, backgroundColor: COLORS.bg },
  list: { padding: 16, paddingBottom: 32 },
  heading: { fontSize: 18, fontWeight: '800', color: COLORS.ink },
  sub: { fontSize: 12, color: COLORS.muted, marginBottom: 12 },
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 10, borderWidth: 1, borderColor: COLORS.border },
  meta: { fontSize: 11, fontWeight: '700', color: COLORS.primary, marginBottom: 4 },
  qText: { fontSize: 14, fontWeight: '600', color: COLORS.ink, marginBottom: 8 },
  btn: { paddingVertical: 6 },
  btnText: { fontSize: 12, fontWeight: '700', color: COLORS.primary },
  solBox: { backgroundColor: COLORS.bg, padding: 10, borderRadius: 8, marginTop: 4 },
  ans: { fontSize: 13, fontWeight: '700', color: COLORS.low, marginBottom: 4 },
  step: { fontSize: 12, color: COLORS.ink, marginBottom: 2 },
  tip: { fontSize: 12, color: COLORS.medium, marginTop: 4, fontWeight: '600' },
});
