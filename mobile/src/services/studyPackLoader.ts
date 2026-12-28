/**
 * Offline loader for bundled UPMSP Class 12 NotebookLM study packs.
 * Performs zero network calls; reads static JSON assets bundled inside the APK.
 */

export interface StudyPackMcq {
  id: string;
  unit: string;
  question: string;
  options: string[];
  answer_index: number;
  explanation: string;
  citation?: string;
  correct_answer?: string;
  solution_steps?: string[];
  quick_tip?: string;
  source_type?: string;
  verified?: boolean;
}

export interface StudyPackFlashcard {
  id: string;
  unit: string;
  front: string;
  back: string;
  citation?: string;
  correct_answer?: string;
  solution_steps?: string[];
  quick_tip?: string;
  source_type?: string;
  verified?: boolean;
}

export interface StudyPackDescriptive {
  id: string;
  unit: string;
  marks: number;
  question: string;
  correct_answer: string;
  solution_steps: string[];
  quick_tip?: string;
  source_type?: string;
  verified?: boolean;
}

export interface MindMapNode {
  id: string;
  label: string;
  children: MindMapNode[];
}

export interface TopicFrequencyRow {
  topic: string;
  unit: string;
  frequency: number;
  years: string[];
  sets: string[];
  notes?: string;
}

export interface StudyPackManifestEntry {
  id: string;
  code: string;
  name: string;
  files: {
    mcqs: string;
    flashcards: string;
    mindmap: string;
    topic_frequency: string;
  };
  counts: {
    mcqs?: number;
    flashcards?: number;
    topic_frequency?: number;
  };
}

export interface StudyPackManifest {
  schema_version: string;
  generated_at: string;
  subjects: StudyPackManifestEntry[];
}

export interface SubjectStudyPack {
  mcqs: { subject: string; generated_at: string; items: StudyPackMcq[] };
  flashcards: { subject: string; generated_at: string; items: StudyPackFlashcard[] };
  mindmap: { subject: string; generated_at: string; title: string; root: MindMapNode };
  topicFrequency: { subject: string; generated_at: string; rows: TopicFrequencyRow[] };
}

type PackRegistry = Record<string, () => SubjectStudyPack>;

const PACK_REGISTRY: PackRegistry = {};

export function registerStudyPack(subjectId: string, loader: () => SubjectStudyPack): void {
  PACK_REGISTRY[subjectId] = loader;
}

export function listRegisteredStudyPacks(): string[] {
  return Object.keys(PACK_REGISTRY).sort();
}

export function loadStudyPack(subjectId: string): SubjectStudyPack | null {
  const loader = PACK_REGISTRY[subjectId];
  return loader ? loader() : null;
}

export function filterMcqsByUnit(pack: SubjectStudyPack, unit: string): StudyPackMcq[] {
  const target = unit.trim().toLowerCase();
  return pack.mcqs.items.filter((item) => item.unit.toLowerCase().includes(target));
}

export function getHighFrequencyTopics(
  pack: SubjectStudyPack,
  minFrequency = 2
): TopicFrequencyRow[] {
  return [...pack.topicFrequency.rows]
    .filter((row) => row.frequency >= minFrequency)
    .sort((a, b) => b.frequency - a.frequency);
}
