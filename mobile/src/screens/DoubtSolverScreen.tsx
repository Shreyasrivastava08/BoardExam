import React, { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import { hydrateOfflinePack } from '../services/offlinePackStore';
import { askGroundedDoubt, type DoubtCitation } from '../services/ragApiClient';
import { COLORS } from '../theme';

const SUBJECT_IDS = ['151-Physics', '152-Chemistry', '153-Biology', '131-Math', '117-English', '101-Hindi'];

export function DoubtSolverScreen() {
  const [subject, setSubject] = useState('151-Physics');
  const [query, setQuery] = useState('');
  const [answer, setAnswer] = useState('');
  const [mode, setMode] = useState('');
  const [citations, setCitations] = useState<DoubtCitation[]>([]);

  const handleAsk = async () => {
    if (!query.trim()) return;
    const online = await askGroundedDoubt(subject, query.trim());
    if (online) {
      setAnswer(online.answer);
      setCitations(online.citations);
      setMode(online.mode);
      return;
    }
    const pack = await hydrateOfflinePack(subject);
    const term = query.trim().toLowerCase();
    const hits = pack.mcqs.filter(
      (m) => m.question.toLowerCase().includes(term) || m.explanation.toLowerCase().includes(term)
    );
    setMode('Offline Search Mode');
    setAnswer(hits.map((h) => `• ${h.question}\n  → ${h.explanation}`).join('\n\n') || 'No local match found.');
    setCitations(
      hits.map((h) => ({ question_id: h.id, year: 'local', set_code: '', unit: h.unit, text: h.question, answer: h.explanation, similarity_score: 1 }))
    );
  };

  return (
    <ScrollView style={styles.root} contentContainerStyle={styles.content}>
      <Text style={styles.heading}>Grounded Doubt Solver</Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
        {SUBJECT_IDS.map((id) => (
          <Pressable key={id} onPress={() => setSubject(id)} style={[styles.chip, subject === id && styles.chipActive]}>
            <Text style={[styles.chipText, subject === id && styles.chipTextActive]}>{id}</Text>
          </Pressable>
        ))}
      </ScrollView>
      <TextInput
        value={query}
        onChangeText={setQuery}
        placeholder="Ask a UPMSP Class 12 doubt..."
        style={styles.input}
      />
      <Pressable onPress={() => void handleAsk()} style={styles.askBtn}>
        <Text style={styles.askText}>Solve Doubt</Text>
      </Pressable>
      {mode ? <Text style={styles.mode}>Mode: {mode}</Text> : null}
      {answer ? <View style={styles.box}><Text style={styles.ans}>{answer}</Text></View> : null}
      {citations.map((c) => (
        <View key={c.question_id} style={styles.cite}>
          <Text style={styles.citeMeta}>{c.unit} • {c.year} {c.set_code} • {Math.round(c.similarity_score * 100)}% match</Text>
          <Text style={styles.citeText}>{c.text}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 16 },
  heading: { fontSize: 18, fontWeight: '700', color: COLORS.ink, marginBottom: 8 },
  chips: { marginBottom: 10 },
  chip: { paddingHorizontal: 10, paddingVertical: 6, borderRadius: 14, backgroundColor: COLORS.slateSoft, marginRight: 6 },
  chipActive: { backgroundColor: COLORS.primary },
  chipText: { fontSize: 12, color: COLORS.ink, fontWeight: '600' },
  chipTextActive: { color: COLORS.surface },
  input: { backgroundColor: COLORS.surface, borderWidth: 1, borderColor: COLORS.border, borderRadius: 8, padding: 10, marginBottom: 10 },
  askBtn: { backgroundColor: COLORS.primary, padding: 12, borderRadius: 8, alignItems: 'center', marginBottom: 10 },
  askText: { color: COLORS.surface, fontWeight: '700' },
  mode: { fontSize: 12, fontWeight: '600', color: COLORS.medium, marginBottom: 6 },
  box: { backgroundColor: COLORS.surface, padding: 12, borderRadius: 8, marginBottom: 10, borderWidth: 1, borderColor: COLORS.border },
  ans: { fontSize: 14, color: COLORS.ink, lineHeight: 20 },
  cite: { backgroundColor: COLORS.primarySoft, padding: 10, borderRadius: 8, marginBottom: 6 },
  citeMeta: { fontSize: 11, fontWeight: '700', color: COLORS.primary },
  citeText: { fontSize: 13, color: COLORS.ink },
});
