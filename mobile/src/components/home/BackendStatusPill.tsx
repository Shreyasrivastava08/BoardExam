import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { getWarmupStatus, subscribeWarmup, type WarmupStatus } from '@/services/backendWarmup';
import { COLORS } from '@/theme';

const STATUS_META: Record<Exclude<WarmupStatus, 'idle'>, { label: string; dot: string; bg: string; fg: string }> = {
  waking: { label: 'सर्वर जाग रहा है…', dot: COLORS.medium, bg: COLORS.mediumSoft, fg: COLORS.medium },
  ready: { label: 'सर्वर तैयार', dot: COLORS.low, bg: COLORS.lowSoft, fg: COLORS.low },
  offline: { label: 'ऑफ़लाइन मोड', dot: COLORS.muted, bg: COLORS.slateSoft, fg: COLORS.muted },
};

export function BackendStatusPill() {
  const [status, setStatus] = useState<WarmupStatus>(getWarmupStatus());

  useEffect(() => subscribeWarmup(setStatus), []);

  if (status === 'idle') return null;
  const meta = STATUS_META[status];

  return (
    <View style={[styles.pill, { backgroundColor: meta.bg }]} accessibilityRole="text">
      <View style={[styles.dot, { backgroundColor: meta.dot }]} />
      <Text style={[styles.label, { color: meta.fg }]}>{meta.label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  pill: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    gap: 6,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
  },
  dot: {
    width: 7,
    height: 7,
    borderRadius: 999,
  },
  label: {
    fontSize: 11,
    fontWeight: '700',
  },
});
