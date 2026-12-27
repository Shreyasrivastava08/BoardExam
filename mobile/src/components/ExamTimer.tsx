import React, { useEffect, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { COLORS } from '../theme';

const TOTAL_SECONDS = 3 * 3600 + 15 * 60; // 3 hours 15 minutes

function formatTime(secs: number): string {
  const h = Math.floor(secs / 3600);
  const m = Math.floor((secs % 3600) / 60);
  const s = secs % 60;
  return [h, m, s].map((v) => String(v).padStart(2, '0')).join(':');
}

export function ExamTimer() {
  const [remaining, setRemaining] = useState(TOTAL_SECONDS);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running || remaining <= 0) return;
    const id = setInterval(() => {
      setRemaining((prev) => {
        if (prev <= 1) {
          setRunning(false);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, [running, remaining]);

  const urgent = remaining < 900;

  return (
    <View style={styles.container}>
      <View>
        <Text style={styles.label}>EXAM TIMER (3h 15m)</Text>
        <Text style={[styles.clock, urgent && { color: COLORS.high }]}>{formatTime(remaining)}</Text>
      </View>
      <View style={styles.buttons}>
        <Pressable
          onPress={() => setRunning((r) => !r)}
          style={[styles.btn, { backgroundColor: running ? COLORS.medium : COLORS.primary }]}
        >
          <Text style={styles.btnText}>{running ? 'Pause' : 'Start'}</Text>
        </Pressable>
        <Pressable
          onPress={() => {
            setRunning(false);
            setRemaining(TOTAL_SECONDS);
          }}
          style={[styles.btn, styles.resetBtn]}
        >
          <Text style={[styles.btnText, { color: COLORS.ink }]}>Reset</Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: COLORS.surface,
    padding: 14,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: COLORS.border,
    marginBottom: 14,
  },
  label: { fontSize: 10, fontWeight: '800', color: COLORS.muted, letterSpacing: 0.6 },
  clock: { fontSize: 24, fontWeight: '800', color: COLORS.ink, fontVariant: ['tabular-nums'] },
  buttons: { flexDirection: 'row', gap: 8 },
  btn: { paddingHorizontal: 14, paddingVertical: 9, borderRadius: 8 },
  resetBtn: { backgroundColor: COLORS.slateSoft },
  btnText: { fontSize: 13, fontWeight: '800', color: '#FFFFFF' },
});
