import React, { useMemo, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { ExamShiftConfig } from '@/types/v2Upgrades';
import { COLORS } from '@/theme';

const MORNING_SUBJECTS = new Set(['101-Hindi', '117-English', 'hindi', 'english']);

const SHIFTS: Record<'morning' | 'afternoon', ExamShiftConfig> = {
  morning: {
    mode: 'morning',
    start: '8:30 AM',
    end: '11:45 AM',
    readingMinutes: 15,
    writingMinutes: 180,
    labelHi: 'सुबह शिफ़्ट (8:30 AM–11:45 AM)',
  },
  afternoon: {
    mode: 'afternoon',
    start: '2:00 PM',
    end: '5:15 PM',
    readingMinutes: 15,
    writingMinutes: 180,
    labelHi: 'दोपहर शिफ़्ट (2:00 PM–5:15 PM)',
  },
};

interface ShiftModeBannerProps {
  subject: string;
}

export function ShiftModeBanner({ subject }: ShiftModeBannerProps) {
  const defaultMode = useMemo<'morning' | 'afternoon'>(
    () => (MORNING_SUBJECTS.has(subject) ? 'morning' : 'afternoon'),
    [subject]
  );
  const [enabled, setEnabled] = useState(false);
  const [mode, setMode] = useState<'morning' | 'afternoon'>(defaultMode);
  const activeShift = SHIFTS[mode];

  return (
    <View style={styles.wrap}>
      <View style={styles.topRow}>
        <Pressable
          onPress={() => setEnabled((v) => !v)}
          style={[styles.toggle, enabled && styles.toggleOn]}
        >
          <Text style={[styles.toggleText, enabled && styles.toggleTextOn]}>
            {enabled ? '✓ ' : ''}बोर्ड परीक्षा शिफ़्ट मोड
          </Text>
        </Pressable>
        <Text style={styles.shiftBadge}>{activeShift.labelHi}</Text>
      </View>

      {enabled && (
        <View style={styles.switchRow}>
          {(['morning', 'afternoon'] as const).map((m) => (
            <Pressable
              key={m}
              onPress={() => setMode(m)}
              style={[styles.modeBtn, mode === m && styles.modeBtnActive]}
            >
              <Text style={[styles.modeText, mode === m && styles.modeTextActive]}>
                {SHIFTS[m].labelHi}
              </Text>
            </Pressable>
          ))}
        </View>
      )}

      <Text style={styles.reminder}>
        कोई नेगेटिव मार्किंग नहीं — सभी प्रश्न हल करें
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { backgroundColor: COLORS.surface, borderRadius: 10, padding: 10, marginBottom: 10, borderWidth: 1, borderColor: COLORS.border, gap: 6 },
  topRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 6 },
  toggle: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 8, backgroundColor: COLORS.slateSoft },
  toggleOn: { backgroundColor: COLORS.primary },
  toggleText: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  toggleTextOn: { color: COLORS.surface },
  shiftBadge: { fontSize: 11, fontWeight: '700', color: COLORS.primary },
  switchRow: { flexDirection: 'row', gap: 6, flexWrap: 'wrap' },
  modeBtn: { flex: 1, minWidth: 130, paddingVertical: 6, paddingHorizontal: 8, borderRadius: 8, backgroundColor: COLORS.bg, borderWidth: 1, borderColor: COLORS.border, alignItems: 'center' },
  modeBtnActive: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  modeText: { fontSize: 11, fontWeight: '600', color: COLORS.muted },
  modeTextActive: { color: COLORS.primary, fontWeight: '700' },
  reminder: { fontSize: 11, fontWeight: '700', color: COLORS.low },
});
