import React, { useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, TextInput } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { flushSyncQueue, getPendingSyncQueue } from '../services/progressSyncQueue';
import { getApiBaseUrl, getNotebookUrls, saveNotebookUrls, setApiBaseUrl, testApiHealth } from '../services/ragApiClient';
import { COLORS } from '../theme';

const SUBJECTS = ['Physics', 'Chemistry', 'Biology', 'Maths', 'English', 'Hindi'];

export function SettingsScreen() {
  const [apiUrl, setApiUrl] = useState('');
  const [status, setStatus] = useState('');
  const [pending, setPending] = useState(0);
  const [notebooks, setNotebooks] = useState<Record<string, string>>({});

  useEffect(() => {
    void getApiBaseUrl().then(setApiUrl);
    void getPendingSyncQueue().then((q) => setPending(q.length));
    void getNotebookUrls().then(setNotebooks);
  }, []);

  const handleSaveAndTest = async () => {
    await setApiBaseUrl(apiUrl);
    const ok = await testApiHealth(apiUrl);
    setStatus(ok ? '✅ Connected to FastAPI backend' : '⚠️ Unreachable (offline fallback active)');
    const sync = await flushSyncQueue();
    setPending(sync.remaining);
  };

  return (
    <SafeAreaView style={styles.safe} edges={['left', 'right', 'bottom']}>
      <ScrollView style={styles.root} contentContainerStyle={styles.content}>
        <Text style={styles.heading}>Cloud Backend &amp; Notebook Settings</Text>
        <Text style={styles.badge}>Build: RAG v2.1.0 · हिन्दी</Text>
        <Text style={styles.label}>Render FastAPI URL</Text>
        <TextInput value={apiUrl} onChangeText={setApiUrl} placeholder="https://upmsp-rag-mock-engine.onrender.com" style={styles.input} />
        <Pressable onPress={() => void handleSaveAndTest()} style={styles.btn}>
          <Text style={styles.btnText}>Save &amp; Test Connection</Text>
        </Pressable>
        {status ? <Text style={styles.status}>{status}</Text> : null}
        <Text style={styles.sub}>Pending offline sync queue items: {pending}</Text>

        <Text style={styles.label}>Per-Subject Gemini Notebook Links</Text>
        {SUBJECTS.map((subj) => (
          <TextInput
            key={subj}
            value={notebooks[subj] || ''}
            onChangeText={(val) => setNotebooks((prev) => ({ ...prev, [subj]: val }))}
            placeholder={`${subj} NotebookLM URL`}
            style={styles.input}
          />
        ))}
        <Pressable onPress={() => void saveNotebookUrls(notebooks)} style={styles.btnSecondary}>
          <Text style={styles.btnText}>Save Notebook Links</Text>
        </Pressable>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  root: { flex: 1, backgroundColor: COLORS.bg },
  content: { paddingHorizontal: 16, paddingVertical: 14, paddingBottom: 32 },
  heading: { fontSize: 18, fontWeight: '700', color: COLORS.ink, marginBottom: 4 },
  badge: { fontSize: 12, fontWeight: '700', color: COLORS.primary, marginBottom: 10 },
  label: { fontSize: 13, fontWeight: '700', color: COLORS.ink, marginTop: 10, marginBottom: 4 },
  input: { backgroundColor: COLORS.surface, borderWidth: 1, borderColor: COLORS.border, borderRadius: 8, padding: 10, marginBottom: 8 },
  btn: { backgroundColor: COLORS.primary, padding: 12, borderRadius: 8, alignItems: 'center', marginBottom: 8 },
  btnSecondary: { backgroundColor: COLORS.low, padding: 12, borderRadius: 8, alignItems: 'center', marginTop: 4 },
  btnText: { color: COLORS.surface, fontWeight: '700' },
  status: { fontSize: 13, color: COLORS.ink, marginBottom: 6 },
  sub: { fontSize: 12, color: COLORS.muted, marginBottom: 8 },
});
