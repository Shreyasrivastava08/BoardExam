import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { resolveAudioAsset } from '../data/audioRegistry';
import { COLORS } from '../theme';
import type { AudioTrack } from '../types';

interface AudioTrackCardProps {
  track: AudioTrack;
  isActive: boolean;
  isPlaying: boolean;
  listened: boolean;
  onPress: () => void;
  onToggleListened: () => void;
}

export function AudioTrackCard({
  track, isActive, isPlaying, listened, onPress, onToggleListened,
}: AudioTrackCardProps) {
  const available = resolveAudioAsset(track.fileKey) !== null;

  return (
    <Pressable onPress={onPress} disabled={!available} style={[styles.card, isActive && styles.cardActive]}>
      <View style={styles.header}>
        <Text style={styles.chapter} numberOfLines={1}>{track.chapter}</Text>
        <Text style={styles.duration}>{track.durationLabel}</Text>
      </View>

      <View style={styles.row}>
        <Ionicons
          name={!available ? 'cloud-offline-outline' : isActive && isPlaying ? 'pause-circle' : 'play-circle'}
          size={30}
          color={available ? COLORS.primary : COLORS.muted}
        />
        <View style={styles.info}>
          <Text style={styles.title}>{track.title}</Text>
          {!available ? (
            <Text style={styles.missing}>
              Audio coming soon — drop MP3 in assets/audio/{track.subject}/
            </Text>
          ) : null}
        </View>
      </View>

      <View style={styles.footer}>
        <Pressable onPress={onToggleListened} style={[styles.badge, listened && styles.badgeDone]}>
          <Text style={[styles.badgeText, listened && styles.badgeTextDone]}>
            {listened ? '✓ Listened' : 'Mark Listened'}
          </Text>
        </Pressable>
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  cardActive: { borderColor: COLORS.primary, backgroundColor: COLORS.primarySoft },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  chapter: { flex: 1, fontSize: 12, fontWeight: '700', color: COLORS.primary, paddingRight: 8 },
  duration: { fontSize: 12, fontWeight: '700', color: COLORS.muted },
  row: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  info: { flex: 1 },
  title: { fontSize: 15, fontWeight: '700', color: COLORS.ink },
  missing: { fontSize: 12, color: COLORS.medium, marginTop: 4, fontWeight: '600' },
  footer: { flexDirection: 'row', justifyContent: 'flex-end', marginTop: 10 },
  badge: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999, backgroundColor: COLORS.slateSoft },
  badgeDone: { backgroundColor: COLORS.lowSoft },
  badgeText: { fontSize: 11, fontWeight: '800', color: COLORS.muted },
  badgeTextDone: { color: COLORS.low },
});
