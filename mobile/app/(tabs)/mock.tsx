import React, { useMemo, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useSubject } from '@/context/SubjectContext';
import { MockExamScreen } from '@/screens/MockExamScreen';
import { MockReviewScreen } from '@/screens/MockReviewScreen';
import type { MockPaper, MockQuestion } from '@/services/mockEngineClient';
import { getBundledPack } from '@/services/offlinePackStore';
import { COLORS } from '@/theme';

const SLUG_TO_PACK_ID: Record<string, string> = {
  physics: '151-Physics',
  chemistry: '152-Chemistry',
  biology: '153-Biology',
  maths: '131-Math',
  english: '117-English',
  hindi: '101-Hindi',
};

function buildOfflineMock(packId: string): MockPaper {
  const pack = getBundledPack(packId);
  const toMockQ = (id: string, unit: string, text: string, marks: number, qType: string, ans: string, steps: string[], verified: boolean): MockQuestion => ({
    id, cluster_id: `cls-${id}`, subject: packId, text, marks, unit, question_type: qType,
    bloom_level: 'Understand', difficulty: 'Medium', is_synthetic: true,
    answer_key: {
      steps: steps.map((s, i) => ({ step_number: i + 1, explanation: s, formula_or_equation: '', step_marks: 1 })),
      final_answer: ans,
      is_numerical: false,
      verification: { status: verified ? 'verified' : 'not_applicable', verifier_method: verified ? 'sympy' : 'none', notes: '' },
    },
  });
  const secA = pack.mcqs.slice(0, 6).map((m) =>
    toMockQ(m.id, m.unit, m.question, 1, 'mcq', m.correct_answer || m.options[m.answer_index], m.solution_steps ?? [m.explanation], !!m.verified)
  );
  const desc = pack.descriptive ?? [];
  const orPair = desc.length >= 2
    ? [{
        slot_number: 1,
        marks: desc[0].marks,
        primary: toMockQ(desc[0].id, desc[0].unit, desc[0].question, desc[0].marks, 'long', desc[0].correct_answer, desc[0].solution_steps, !!desc[0].verified),
        alternative: toMockQ(desc[1].id, desc[1].unit, desc[1].question, desc[1].marks, 'long', desc[1].correct_answer, desc[1].solution_steps, !!desc[1].verified),
      }]
    : [];
  const totalMarks = secA.reduce((a, b) => a + b.marks, 0) + (orPair[0]?.marks ?? 0);
  return {
    paper_id: `offline-${packId}`,
    subject: packId,
    total_marks: totalMarks,
    total_minutes: 195,
    reading_minutes: 15,
    writing_minutes: 180,
    negative_marking: 0,
    sections: [
      { code: 'A', title: 'Multiple Choice Questions', question_type: 'mcq', marks_per_question: 1, total_marks: secA.length, questions: secA, or_slots: [] },
      ...(orPair.length ? [{ code: 'E', title: 'Long Answer (Internal OR)', question_type: 'long', marks_per_question: orPair[0].marks, total_marks: orPair[0].marks, questions: [], or_slots: orPair }] : []),
    ],
    difficulty_summary: { Medium: secA.length + orPair.length * 2 },
    unit_coverage: {},
  };
}

export default function MockTab() {
  const { activeSlug } = useSubject();
  const packId = SLUG_TO_PACK_ID[activeSlug] ?? '151-Physics';
  const paper = useMemo(() => buildOfflineMock(packId), [packId]);
  const [submitted, setSubmitted] = useState<MockPaper | null>(null);

  if (submitted) {
    return (
      <SafeAreaView style={styles.safe} edges={['left', 'right']}>
        <Pressable onPress={() => setSubmitted(null)} style={styles.backBtn}>
          <Text style={styles.backText}>← Retake Timed Mock</Text>
        </Pressable>
        <MockReviewScreen paper={submitted} />
      </SafeAreaView>
    );
  }
  return (
    <SafeAreaView style={styles.safe} edges={['left', 'right']}>
      <MockExamScreen paper={paper} onSubmitPaper={(p) => setSubmitted(p)} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  backBtn: { padding: 10, backgroundColor: COLORS.surface, borderBottomWidth: 1, borderBottomColor: COLORS.border },
  backText: { fontSize: 13, fontWeight: '700', color: COLORS.primary },
});
