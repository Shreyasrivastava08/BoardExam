import React, { useEffect, useMemo, useState } from 'react';
import { FlatList, StyleSheet, Text, View } from 'react-native';
import { AudioMiniPlayer } from '@/components/AudioMiniPlayer';
import { AudioTrackCard } from '@/components/AudioTrackCard';
import { NcertVerifyBanner } from '@/components/audio/NcertVerifyBanner';
import { FilterChipRow } from '@/components/FilterChipRow';
import audioManifest from '../../assets/audio/audio_manifest.json';
import { useSubject } from '@/context/SubjectContext';
import { getTracksForSubject } from '@/data/audioRegistry';
import { useAudioPlayer } from '@/hooks/useAudioPlayer';
import { useAudioProgress } from '@/hooks/useAudioProgress';
import { COLORS } from '@/theme';

export default function AudioRevisionScreen() {
  const { activeSlug, subjectMeta } = useSubject();
  const { isListened, toggleListened } = useAudioProgress();
  const player = useAudioPlayer();
  const [chapter, setChapter] = useState('All');

  useEffect(() => {
    setChapter('All');
  }, [activeSlug]);

  const tracks = useMemo(() => getTracksForSubject(activeSlug), [activeSlug]);
  const manifestForSubject = useMemo(
    () => audioManifest.filter((entry) => entry.subject === activeSlug),
    [activeSlug]
  );
  const offlineLabel = manifestForSubject.length > 0
    ? `ऑफ़लाइन मैनिफेस्ट: ${manifestForSubject.length} ट्रैक सूचीबद्ध (${tracks.length} लोकल तैयार)`
    : 'ऑफ़लाइन मैनिफेस्ट: इस विषय के लिए अभी कोई ट्रैक दर्ज नहीं';
  const chapters = useMemo(
    () => ['All', ...Array.from(new Set(tracks.map((t) => t.chapter)))],
    [tracks]
  );
  const visible = useMemo(
    () => tracks.filter((t) => chapter === 'All' || t.chapter === chapter),
    [tracks, chapter]
  );

  return (
    <View style={styles.screen}>
      <View style={styles.header}>
        <Text style={styles.heading}>Class 12 {subjectMeta.label} Audio</Text>
        <NcertVerifyBanner localCount={manifestForSubject.length} offlineLabel={offlineLabel} />
        <FilterChipRow label="Chapter" options={chapters} selected={chapter} onSelect={setChapter} />
      </View>

      <FlatList
        data={visible}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.list}
        renderItem={({ item }) => (
          <AudioTrackCard
            track={item}
            isActive={player.activeTrack?.id === item.id}
            isPlaying={player.isPlaying}
            listened={isListened(activeSlug, item.id)}
            onPress={() => {
              if (player.activeTrack?.id === item.id) player.togglePlay();
              else player.loadAndPlay(item);
            }}
            onToggleListened={() => toggleListened(activeSlug, item.id)}
          />
        )}
        ListEmptyComponent={
          <Text style={styles.empty}>
            No audio tracks listed yet — add MP3s to assets/audio/{activeSlug}/.
          </Text>
        }
      />

      {player.activeTrack ? (
        <AudioMiniPlayer
          track={player.activeTrack}
          isPlaying={player.isPlaying}
          positionSec={player.positionSec}
          durationSec={player.durationSec}
          speed={player.speed}
          onTogglePlay={player.togglePlay}
          onSeekBack={() => player.seekBy(-15)}
          onSeekForward={() => player.seekBy(15)}
          onCycleSpeed={player.cycleSpeed}
        />
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: COLORS.bg },
  header: { backgroundColor: COLORS.surface, paddingHorizontal: 14, paddingTop: 12, paddingBottom: 6, borderBottomWidth: 1, borderBottomColor: COLORS.border },
  heading: { fontSize: 15, fontWeight: '800', color: COLORS.ink, marginBottom: 8 },
  list: { padding: 14, paddingBottom: 24 },
  empty: { textAlign: 'center', marginTop: 40, color: COLORS.muted, fontSize: 14, fontWeight: '600' },
});
