import React from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { OrSlot } from '../services/mockEngineClient';
import { COLORS } from '../theme';

interface OrChoiceGroupProps {
  sectionCode: string;
  slot: OrSlot;
  selectedId: string | null;
  locked: boolean;
  onChoose: (questionId: string) => void;
}

export function OrChoiceGroup({ sectionCode, slot, selectedId, locked, onChoose }: OrChoiceGroupProps) {
  const options = [
    { label: 'Option A', q: slot.primary },
    { label: 'OR / अथवा — Option B', q: slot.alternative },
  ];

  return (
    <View style={styles.container}>
      <Text style={styles.title}>{sectionCode}{slot.slot_number}. Internal Choice [{slot.marks} marks]</Text>
      {options.map(({ label, q }) => {
        const active = selectedId === q.id;
        return (
          <Pressable
            key={q.id}
            disabled={locked}
            onPress={() => onChoose(q.id)}
            style={[styles.box, active && styles.activeBox]}
          >
            <Text style={styles.label}>{label}{active ? ' (Selected)' : ''}</Text>
            <Text style={styles.text}>{q.text}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { backgroundColor: COLORS.surface, borderRadius: 10, padding: 12, marginBottom: 10, borderWidth: 1, borderColor: COLORS.border },
  title: { fontSize: 13, fontWeight: '700', color: COLORS.primary, marginBottom: 8 },
  box: { padding: 10, borderRadius: 8, backgroundColor: COLORS.bg, marginBottom: 6, borderWidth: 1, borderColor: COLORS.border },
  activeBox: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  label: { fontSize: 11, fontWeight: '700', color: COLORS.muted, marginBottom: 4 },
  text: { fontSize: 14, color: COLORS.ink },
});
