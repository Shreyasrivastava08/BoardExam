import { createAudioPlayer, setAudioModeAsync, type AudioPlayer } from 'expo-audio';
import { useCallback, useEffect, useRef, useState } from 'react';
import { resolveAudioAsset } from '../data/audioRegistry';
import type { AudioTrack } from '../types';

const SPEEDS = [1, 1.25, 1.5, 2] as const;

export function useAudioPlayer() {
  const playerRef = useRef<AudioPlayer | null>(null);
  const [activeTrack, setActiveTrack] = useState<AudioTrack | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [positionSec, setPositionSec] = useState(0);
  const [durationSec, setDurationSec] = useState(0);
  const [speedIdx, setSpeedIdx] = useState(0);

  const unload = useCallback(() => {
    if (playerRef.current) {
      playerRef.current.remove();
      playerRef.current = null;
    }
    setIsPlaying(false);
    setPositionSec(0);
    setDurationSec(0);
  }, []);

  useEffect(() => {
    setAudioModeAsync({ playsInSilentMode: true, shouldPlayInBackground: true }).catch(() => {});
    return unload;
  }, [unload]);

  useEffect(() => {
    const timer = setInterval(() => {
      const p = playerRef.current;
      if (!p) return;
      setPositionSec(p.currentTime || 0);
      setDurationSec(p.duration || 0);
      setIsPlaying(Boolean(p.playing));
    }, 500);
    return () => clearInterval(timer);
  }, []);

  const loadAndPlay = useCallback((track: AudioTrack) => {
    const asset = resolveAudioAsset(track.fileKey);
    if (asset === null) return false;
    unload();
    const player = createAudioPlayer(asset);
    player.setPlaybackRate(SPEEDS[speedIdx]);
    player.play();
    playerRef.current = player;
    setActiveTrack(track);
    setIsPlaying(true);
    return true;
  }, [speedIdx, unload]);

  const togglePlay = useCallback(() => {
    const p = playerRef.current;
    if (!p) return;
    if (p.playing) p.pause();
    else p.play();
    setIsPlaying(!p.playing);
  }, []);

  const seekBy = useCallback((deltaSec: number) => {
    const p = playerRef.current;
    if (!p) return;
    const max = p.duration || 0;
    const target = Math.max(0, Math.min(max, (p.currentTime || 0) + deltaSec));
    p.seekTo(target);
    setPositionSec(target);
  }, []);

  const cycleSpeed = useCallback(() => {
    setSpeedIdx((prev) => {
      const next = (prev + 1) % SPEEDS.length;
      if (playerRef.current) playerRef.current.setPlaybackRate(SPEEDS[next]);
      return next;
    });
  }, []);

  return {
    activeTrack, isPlaying, positionSec, durationSec,
    speed: SPEEDS[speedIdx], loadAndPlay, togglePlay, seekBy, cycleSpeed, unload,
  };
}
