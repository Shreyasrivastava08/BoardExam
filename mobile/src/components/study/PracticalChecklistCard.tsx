import React, { useCallback, useEffect, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import {
  getPracticalChecklist,
  getPracticalMeta,
  getPracticalScores,
  setPracticalScore,
  togglePracticalItem,
} from '@/stores/practicalChecklistStore';
import type { PracticalChecklistItem } from '@/types/v2Upgrades';
import { COLORS } from '@/theme';

const SUBJECTS = [
  { id: '151-Physics', label: 'Physics' },
  { id: '152-Chemistry', label: 'Chemistry' },
  { id: '153-Biology', label: 'Biology' },
];

const META = getPracticalMeta();

export function PracticalChecklistCard() {
  const [subject, setSubject] = useState('151-Physics');
  const [items, setItems] = useState<PracticalChecklistItem[]>([]);
  const [score, setScore] = useState(0);

  const load = useCallback(async (subj: string) => {
    const [nextItems, scores] = await Promise.all([
      getPracticalChecklist(subj),
      getPracticalScores(),
    ]);
    setItems(nextItems);
    setScore(scores[subj] ?? 0);
  }, []);

  useEffect(() => {
    void load(subject);
  }, [subject, load]);

  const handleToggle = async (id: string) => {
    await togglePracticalItem(id);
    await load(subject);
  };

  const handleScoreDelta = async (delta: number) => {
    const updated = await setPracticalScore(subject, score + delta);
    setScore(updated);
  };

  const done = items.filter((i) => i.checked).length;
  const experiments = items.filter((i) => i.category === 'experiment');
  const viva = items.filter((i) => i.category === 'viva');

  return (
    <View style={styles.card}>
      <Text style={styles.title}>प्रयोगात्मक परीक्षा चेकलिस्ट (30 अंक)</Text>
      <Text style={styles.sub}>{META.windowLabelHi} • पास अंक: {META.passScore}/{META.maxScore}</Text>

      <View style={styles.tabs}>
        {SUBJECTS.map((s) => (
          <Pressable
            key={s.id}
            onPress={() => setSubject(s.id)}
            style={[styles.tab, subject === s.id && styles.tabActive]}
          >
            <Text style={[styles.tabText, subject === s.id && styles.tabTextActive]}>{s.label}</Text>
          </Pressable>
        ))}
      </View>

      <View style={styles.scoreRow}>
        <Text style={styles.scoreLabel}>
          पूर्ण: {done}/{items.length} • स्व-मूल्यांकन: {score}/{META.maxScore}
        </Text>
        <View style={styles.stepper}>
          <Pressable onPress={() => void handleScoreDelta(-1)} style={styles.stepBtn}>
            <Text style={styles.stepText}>−</Text>
          </Pressable>
          <Pressable onPress={() => void handleScoreDelta(1)} style={styles.stepBtn}>
            <Text style={styles.stepText}>+</Text>
          </Pressable>
        </View>
      </View>

      <Text style={styles.group}>प्रयोग (Experiments)</Text>
      {experiments.map((item) => (
        <Pressable key={item.id} onPress={() => void handleToggle(item.id)} style={styles.row}>
          <Text style={styles.box}>{item.checked ? '☑' : '☐'}</Text>
          <Text style={[styles.label, item.checked && styles.labelDone]}>{item.titleHi}</Text>
        </Pressable>
      ))}

      <Text style={styles.group}>मौखिक (Viva)</Text>
      {viva.map((item) => (
        <Pressable key={item.id} onPress={() => void handleToggle(item.id)} style={styles.row}>
          <Text style={styles.box}>{item.checked ? '☑' : '☐'}</Text>
          <Text style={[styles.label, item.checked && styles.labelDone]}>{item.titleHi}</Text>
        </Pressable>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  title: { fontSize: 15, fontWeight: '800', color: COLORS.ink },
  sub: { fontSize: 11, color: COLORS.muted, marginTop: 2, marginBottom: 8 },
  tabs: { flexDirection: 'row', gap: 6, marginBottom: 8 },
  tab: { flex: 1, paddingVertical: 6, borderRadius: 8, backgroundColor: COLORS.slateSoft, alignItems: 'center' },
  tabActive: { backgroundColor: COLORS.primary },
  tabText: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  tabTextActive: { color: COLORS.surface },
  scoreRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', backgroundColor: COLORS.bg, padding: 8, borderRadius: 8, marginBottom: 8 },
  scoreLabel: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  stepper: { flexDirection: 'row', gap: 6 },
  stepBtn: { width: 26, height: 26, borderRadius: 6, backgroundColor: COLORS.primarySoft, alignItems: 'center', justifyContent: 'center' },
  stepText: { fontSize: 16, fontWeight: '800', color: COLORS.primary },
  group: { fontSize: 12, fontWeight: '700', color: COLORS.primary, marginTop: 6, marginBottom: 4 },
  row: { flexDirection: 'row', alignItems: 'flex-start', gap: 8, paddingVertical: 4 },
  box: { fontSize: 15, color: COLORS.primary, lineHeight: 20 },
  label: { flex: 1, fontSize: 12, color: COLORS.ink, lineHeight: 18 },
  labelDone: { color: COLORS.muted, textDecorationLine: 'line-through' },
});
