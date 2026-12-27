import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { COLORS } from '../theme';
import type { AudioTrack } from '../types';

interface AudioMiniPlayerProps {
  track: AudioTrack;
  isPlaying: boolean;
  positionSec: number;
  durationSec: number;
  speed: number;
  onTogglePlay: () => void;
  onSeekBack: () => void;
  onSeekForward: () => void;
  onCycleSpeed: () => void;
}

const fmt = (sec: number) => {
  const s = Math.max(0, Math.floor(sec));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
};

export function AudioMiniPlayer({
  track, isPlaying, positionSec, durationSec, speed,
  onTogglePlay, onSeekBack, onSeekForward, onCycleSpeed,
}: AudioMiniPlayerProps) {
  const pct = durationSec > 0 ? Math.min(100, (positionSec / durationSec) * 100) : 0;

  return (
    <View style={styles.bar}>
      <View style={styles.trackRow}>
        <Text style={styles.title} numberOfLines={1}>{track.title}</Text>
        <Text style={styles.time}>{fmt(positionSec)} / {fmt(durationSec)}</Text>
      </View>

      <View style={styles.progressTrack}>
        <View style={[styles.progressFill, { width: `${pct}%` }]} />
      </View>

      <View style={styles.controls}>
        <Pressable onPress={onCycleSpeed} style={styles.speedBtn}>
          <Text style={styles.speedText}>{speed}x</Text>
        </Pressable>
        <Pressable onPress={onSeekBack} style={styles.iconBtn}>
          <Text style={styles.seekText}>-15s</Text>
        </Pressable>
        <Pressable onPress={onTogglePlay} style={styles.playBtn}>
          <Ionicons name={isPlaying ? 'pause' : 'play'} size={20} color="#FFFFFF" />
        </Pressable>
        <Pressable onPress={onSeekForward} style={styles.iconBtn}>
          <Text style={styles.seekText}>+15s</Text>
        </Pressable>
        <View style={styles.spacer} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  bar: { backgroundColor: COLORS.surface, borderTopWidth: 1, borderTopColor: COLORS.border, paddingHorizontal: 14, paddingVertical: 10 },
  trackRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 6 },
  title: { flex: 1, fontSize: 13, fontWeight: '800', color: COLORS.ink },
  time: { fontSize: 11, fontWeight: '700', color: COLORS.muted, fontVariant: ['tabular-nums'] },
  progressTrack: { height: 5, borderRadius: 999, backgroundColor: COLORS.slateSoft, overflow: 'hidden', marginBottom: 8 },
  progressFill: { height: '100%', backgroundColor: COLORS.primary, borderRadius: 999 },
  controls: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  speedBtn: { paddingHorizontal: 10, paddingVertical: 6, borderRadius: 8, backgroundColor: COLORS.slateSoft },
  speedText: { fontSize: 12, fontWeight: '800', color: COLORS.ink },
  iconBtn: { paddingHorizontal: 10, paddingVertical: 6 },
  seekText: { fontSize: 12, fontWeight: '800', color: COLORS.primary },
  playBtn: { width: 42, height: 42, borderRadius: 999, backgroundColor: COLORS.primary, alignItems: 'center', justifyContent: 'center' },
  spacer: { width: 40 },
});
