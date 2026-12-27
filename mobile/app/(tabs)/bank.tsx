import React, { useEffect, useMemo, useState } from 'react';
import { FlatList, StyleSheet, Text, View } from 'react-native';
import { EmptySubjectState } from '@/components/EmptySubjectState';
import { FilterChipRow } from '@/components/FilterChipRow';
import { QuestionCard } from '@/components/QuestionCard';
import { useRevision } from '@/context/RevisionContext';
import { useSubject } from '@/context/SubjectContext';
import { COLORS } from '@/theme';

const TIER_OPTIONS = ['All', 'High', 'Medium', 'Low'];

export default function QuestionBankScreen() {
  const { activeSlug, subjectMeta, bundle, chapterNames } = useSubject();
  const { getStatus, cycleStatus } = useRevision();
  const [chapter, setChapter] = useState('All');
  const [marks, setMarks] = useState('All');
  const [tier, setTier] = useState('All');

  useEffect(() => {
    setChapter('All');
    setMarks('All');
    setTier('All');
  }, [activeSlug]);

  const markOptions = useMemo(() => {
    const vals = Array.from(new Set(bundle.questions.map((q) => q.marks).filter((m): m is number => m !== null)));
    return ['All', ...vals.sort((a, b) => a - b).map(String)];
  }, [bundle.questions]);

  const filtered = useMemo(
    () =>
      bundle.questions.filter((q) => {
        if (chapter !== 'All' && q.chapter !== chapter) return false;
        if (marks !== 'All' && String(q.marks ?? '') !== marks) return false;
        if (tier !== 'All' && q.probability_tier !== tier) return false;
        return true;
      }),
    [bundle.questions, chapter, marks, tier]
  );

  if (bundle.questions.length === 0) {
    return (
      <View style={styles.emptyWrap}>
        <EmptySubjectState subjectLabel={subjectMeta.label} />
      </View>
    );
  }

  return (
    <View style={styles.screen}>
      <View style={styles.filters}>
        <FilterChipRow label="Chapter" options={chapterNames} selected={chapter} onSelect={setChapter} />
        <FilterChipRow label="Marks" options={markOptions} selected={marks} onSelect={setMarks} />
        <FilterChipRow label="Probability Tier" options={TIER_OPTIONS} selected={tier} onSelect={setTier} />
        <Text style={styles.count}>{subjectMeta.label}: {filtered.length} question(s) shown</Text>
      </View>

      <FlatList
        data={filtered}
        keyExtractor={(item) => `${activeSlug}_${item.id}`}
        contentContainerStyle={styles.list}
        renderItem={({ item }) => (
          <QuestionCard
            question={item}
            status={getStatus(activeSlug, item.id)}
            onCycleStatus={() => cycleStatus(activeSlug, item.id)}
          />
        )}
        ListEmptyComponent={<Text style={styles.empty}>No questions match the selected filters.</Text>}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: COLORS.bg },
  emptyWrap: { flex: 1, backgroundColor: COLORS.bg, padding: 16 },
  filters: { paddingHorizontal: 14, paddingTop: 12, paddingBottom: 6, backgroundColor: COLORS.surface, borderBottomWidth: 1, borderBottomColor: COLORS.border },
  count: { fontSize: 12, fontWeight: '700', color: COLORS.muted, marginTop: 2 },
  list: { padding: 14, paddingBottom: 32 },
  empty: { textAlign: 'center', marginTop: 40, color: COLORS.muted, fontSize: 14, fontWeight: '600' },
});
