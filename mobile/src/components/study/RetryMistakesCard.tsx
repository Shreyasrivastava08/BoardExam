import React, { useCallback, useEffect, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import {
  getDueMistakes,
  getMistakeStats,
  markReviewed,
  type MistakeStats,
} from '@/stores/mistakeLogStore';
import type { MistakeRecord } from '@/types/v2Upgrades';
import { COLORS } from '@/theme';

const EMPTY_STATS: MistakeStats = {
  total: 0,
  dueNow: 0,
  mastered: 0,
  byBox: { 1: 0, 2: 0, 3: 0, 4: 0 },
  bySubject: {},
};

export function RetryMistakesCard() {
  const [due, setDue] = useState<MistakeRecord[]>([]);
  const [stats, setStats] = useState<MistakeStats>(EMPTY_STATS);
  const [showAns, setShowAns] = useState(false);

  const loadQueue = useCallback(async () => {
    const [nextDue, nextStats] = await Promise.all([getDueMistakes(10), getMistakeStats()]);
    setDue(nextDue);
    setStats(nextStats);
    setShowAns(false);
  }, []);

  useEffect(() => {
    void loadQueue();
  }, [loadQueue]);

  const current = due[0];

  const handleGrade = async (correct: boolean) => {
    if (!current) return;
    await markReviewed(current.questionId, correct);
    await loadQueue();
  };

  return (
    <View style={styles.card}>
      <View style={styles.header}>
        <View>
          <Text style={styles.title}>दोहराएँ (गलत प्रश्न)</Text>
          <Text style={styles.meta}>
            देय: {stats.dueNow} • कुल: {stats.total} • पक्के (Box 4): {stats.mastered}
          </Text>
        </View>
        <Pressable onPress={() => void loadQueue()} style={styles.refreshBtn}>
          <Text style={styles.refreshText}>↻</Text>
        </Pressable>
      </View>

      {current ? (
        <View style={styles.queueBox}>
          <Text style={styles.badge}>
            {current.subject.replace(/^\d+-/, '')} • Box {current.box} • गलत {current.wrongCount}×
          </Text>
          <Text style={styles.prompt}>{current.prompt}</Text>
          <Pressable onPress={() => setShowAns((v) => !v)} style={styles.toggle}>
            <Text style={styles.toggleText}>{showAns ? 'उत्तर छिपाएँ' : 'सही उत्तर देखें'}</Text>
          </Pressable>
          {showAns ? (
            <View style={styles.ansBox}>
              <Text style={styles.ansText}>उत्तर: {current.correctAnswer}</Text>
              {current.explanation ? <Text style={styles.exp}>{current.explanation}</Text> : null}
            </View>
          ) : null}
          <View style={styles.actions}>
            <Pressable onPress={() => void handleGrade(true)} style={[styles.btn, styles.btnOk]}>
              <Text style={styles.btnText}>सही किया ✓</Text>
            </Pressable>
            <Pressable onPress={() => void handleGrade(false)} style={[styles.btn, styles.btnWrong]}>
              <Text style={styles.btnWrongText}>फिर से गलत ✗</Text>
            </Pressable>
          </View>
        </View>
      ) : (
        <View style={styles.emptyBox}>
          <Text style={styles.emptyText}>
            {stats.total > 0
              ? 'आज के सभी देय प्रश्न पूरे हो गए! अगला रिवीज़न समय पर दिखेगा।'
              : 'अभी कोई गलत प्रश्न लॉग नहीं है। Offline Drill में गलत उत्तर यहाँ अपने आप जुड़ेंगे।'}
          </Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  title: { fontSize: 15, fontWeight: '800', color: COLORS.ink },
  meta: { fontSize: 11, color: COLORS.muted, marginTop: 2 },
  refreshBtn: { backgroundColor: COLORS.slateSoft, width: 30, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center' },
  refreshText: { fontSize: 16, fontWeight: '700', color: COLORS.ink },
  queueBox: { backgroundColor: COLORS.bg, borderRadius: 10, padding: 12 },
  badge: { fontSize: 11, fontWeight: '700', color: COLORS.primary, marginBottom: 4 },
  prompt: { fontSize: 14, fontWeight: '600', color: COLORS.ink, marginBottom: 8 },
  toggle: { paddingVertical: 4 },
  toggleText: { fontSize: 12, fontWeight: '700', color: COLORS.primary },
  ansBox: { backgroundColor: COLORS.surface, borderRadius: 8, padding: 10, marginTop: 4, marginBottom: 8, borderWidth: 1, borderColor: COLORS.border },
  ansText: { fontSize: 13, fontWeight: '700', color: COLORS.low },
  exp: { fontSize: 12, color: COLORS.muted, marginTop: 4 },
  actions: { flexDirection: 'row', gap: 8, marginTop: 6 },
  btn: { flex: 1, paddingVertical: 9, borderRadius: 8, alignItems: 'center' },
  btnOk: { backgroundColor: COLORS.low },
  btnWrong: { backgroundColor: COLORS.highSoft, borderWidth: 1, borderColor: COLORS.high },
  btnText: { color: COLORS.surface, fontSize: 12, fontWeight: '700' },
  btnWrongText: { color: COLORS.high, fontSize: 12, fontWeight: '700' },
  emptyBox: { backgroundColor: COLORS.bg, borderRadius: 8, padding: 10 },
  emptyText: { fontSize: 12, color: COLORS.muted },
});
