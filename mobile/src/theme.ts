import type { ProbabilityTier, RevisionStatus } from './types';

export const COLORS = {
  bg: '#F1F5F9',
  surface: '#FFFFFF',
  ink: '#0F172A',
  muted: '#475569',
  border: '#CBD5E1',
  primary: '#1D4ED8',
  primarySoft: '#DBEAFE',
  high: '#B91C1C',
  highSoft: '#FEE2E2',
  medium: '#B45309',
  mediumSoft: '#FEF3C7',
  low: '#047857',
  lowSoft: '#D1FAE5',
  slateSoft: '#E2E8F0',
};

export const TIER_STYLE: Record<ProbabilityTier, { fg: string; bg: string }> = {
  High: { fg: COLORS.high, bg: COLORS.highSoft },
  Medium: { fg: COLORS.medium, bg: COLORS.mediumSoft },
  Low: { fg: COLORS.low, bg: COLORS.lowSoft },
};

export const STATUS_STYLE: Record<RevisionStatus, { fg: string; bg: string }> = {
  'Not Started': { fg: COLORS.muted, bg: COLORS.slateSoft },
  'Needs Revision': { fg: COLORS.medium, bg: COLORS.mediumSoft },
  Mastered: { fg: COLORS.low, bg: COLORS.lowSoft },
};

export const NEXT_STATUS: Record<RevisionStatus, RevisionStatus> = {
  'Not Started': 'Needs Revision',
  'Needs Revision': 'Mastered',
  Mastered: 'Not Started',
};
