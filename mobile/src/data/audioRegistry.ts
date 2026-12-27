import rawManifest from '../../assets/audio/audio_manifest.json';
import type { AudioTrack, SubjectSlug } from '../types';

export const AUDIO_TRACKS: AudioTrack[] = rawManifest as AudioTrack[];

/**
 * Map each manifest fileKey to a static Metro require(...) once the MP3 exists.
 * Example:
 *   'physics/electrostatics_overview.mp3': require('../../assets/audio/physics/electrostatics_overview.mp3'),
 */
const AUDIO_ASSETS: Record<string, number> = {
  // Drop MP3 files into mobile/assets/audio/{subject}/ and uncomment/add static requires here.
};

export function resolveAudioAsset(fileKey: string): number | null {
  return AUDIO_ASSETS[fileKey] ?? null;
}

export function getTracksForSubject(subject: SubjectSlug): AudioTrack[] {
  return AUDIO_TRACKS.filter((track) => track.subject === subject);
}
