import React, { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { FlashcardScreen } from '@/screens/FlashcardScreen';
import { OfflineMcqScreen } from '@/screens/OfflineMcqScreen';
import { COLORS } from '@/theme';

export default function DrillRoute() {
  const [mode, setMode] = useState<'mcqs' | 'cards'>('mcqs');
  return (
    <View style={styles.root}>
      <View style={styles.switchRow}>
        <Pressable onPress={() => setMode('mcqs')} style={[styles.tab, mode === 'mcqs' && styles.active]}>
          <Text style={[styles.label, mode === 'mcqs' && styles.activeLabel]}>MCQs</Text>
        </Pressable>
        <Pressable onPress={() => setMode('cards')} style={[styles.tab, mode === 'cards' && styles.active]}>
          <Text style={[styles.label, mode === 'cards' && styles.activeLabel]}>Flashcards</Text>
        </Pressable>
      </View>
      {mode === 'mcqs' ? <OfflineMcqScreen /> : <FlashcardScreen />}
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg },
  switchRow: { flexDirection: 'row', gap: 8, padding: 12, backgroundColor: COLORS.surface, borderBottomWidth: 1, borderBottomColor: COLORS.border },
  tab: { flex: 1, paddingVertical: 8, borderRadius: 8, alignItems: 'center', backgroundColor: COLORS.slateSoft },
  active: { backgroundColor: COLORS.primary },
  label: { fontSize: 13, fontWeight: '700', color: COLORS.ink },
  activeLabel: { color: COLORS.surface },
});
