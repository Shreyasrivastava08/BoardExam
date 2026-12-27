export type SubjectSlug = 'physics' | 'chemistry' | 'biology' | 'maths' | 'english' | 'hindi';
export type ProbabilityTier = 'High' | 'Medium' | 'Low';
export type RevisionStatus = 'Not Started' | 'Needs Revision' | 'Mastered';

export interface BundleMetadata {
  slug?: SubjectSlug;
  code?: string;
  subject: string;
  display_name?: string;
  target_year: number;
  max_marks?: number;
  duration?: string;
  language_mode?: string;
  generated_at: string;
  total_papers_analyzed: number;
}

export interface ChapterSummary {
  name: string;
  weightage: number;
  high_prob_count: number;
}

export interface QuestionItem {
  id: number;
  chapter: string;
  marks: number | null;
  question_type: string;
  bloom_level: string;
  difficulty: string;
  probability_score: number;
  probability_tier: ProbabilityTier;
  repeat_count: number;
  years_asked: number[];
  text_en: string;
  text_hi: string;
  is_synthetic: boolean;
}

export interface MockPaperSlot {
  question_no: string;
  marks: number;
  cluster_id: number | null;
  or_cluster_id: number | null;
  status: string;
}

export interface MockPaperSection {
  code: string;
  title: string;
  total_marks: number;
  questions: MockPaperSlot[];
}

export interface AudioTrack {
  id: string;
  subject: SubjectSlug;
  chapter: string;
  title: string;
  durationLabel: string;
  fileKey: string;
}

export interface QuestionsBundle {
  metadata: BundleMetadata;
  chapters: ChapterSummary[];
  questions: QuestionItem[];
  mock_paper_2027: {
    duration: string;
    total_marks: number;
    sections: MockPaperSection[];
    warnings: string[];
  };
}
