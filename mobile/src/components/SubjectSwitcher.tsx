import React from 'react';
import { Pressable, ScrollView, StyleSheet, Text } from 'react-native';
import { SUBJECT_LIST } from '@/data/subjects';
import { COLORS } from '@/theme';
import type { SubjectSlug } from '@/types';

interface SubjectSwitcherProps {
  active: SubjectSlug;
  onSelect: (slug: SubjectSlug) => void;
}

export function SubjectSwitcher({ active, onSelect }: SubjectSwitcherProps) {
  return (
    <ScrollView
      horizontal
      showsHorizontalScrollIndicator={false}
      contentContainerStyle={styles.row}
    >
      {SUBJECT_LIST.map((sub) => {
        const isSelected = sub.slug === active;
        return (
          <Pressable
            key={sub.slug}
            onPress={() => onSelect(sub.slug)}
            style={[styles.pill, isSelected && styles.pillActive]}
          >
            <Text style={[styles.text, isSelected && styles.textActive]}>
              {sub.label}
            </Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  row: { gap: 8, paddingVertical: 4 },
  pill: {
    paddingHorizontal: 14,
    paddingVertical: 8,
    borderRadius: 999,
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
  },
  pillActive: { backgroundColor: COLORS.primary, borderColor: COLORS.primary },
  text: { fontSize: 13, fontWeight: '700', color: COLORS.ink },
  textActive: { color: '#FFFFFF' },
});
