import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { COLORS } from '@/theme';

interface EmptySubjectStateProps {
  subjectLabel: string;
}

export function EmptySubjectState({ subjectLabel }: EmptySubjectStateProps) {
  return (
    <View style={styles.box}>
      <Text style={styles.title}>{subjectLabel} has no data yet</Text>
      <Text style={styles.body}>
        No papers analyzed yet — run the backend pipeline for this subject.
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  box: {
    backgroundColor: COLORS.surface,
    padding: 20,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: COLORS.border,
    alignItems: 'center',
    marginTop: 12,
  },
  title: { fontSize: 16, fontWeight: '800', color: COLORS.ink, marginBottom: 6 },
  body: { fontSize: 13, color: COLORS.muted, textAlign: 'center', lineHeight: 19 },
});
