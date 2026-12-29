import React, { useMemo } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import artifactsManifest from '../../../assets/artifacts_manifest.json';
import type { ArtifactManifestEntry } from '@/types/v2Upgrades';
import { COLORS } from '@/theme';

const ENTRIES = artifactsManifest as ArtifactManifestEntry[];

const TYPE_META: Record<'infographic' | 'table' | 'deck', { badge: string; labelHi: string }> = {
  infographic: { badge: 'PNG', labelHi: 'इन्फोग्राफिक' },
  table: { badge: 'CSV', labelHi: 'PYQ आवृत्ति तालिका' },
  deck: { badge: 'PDF', labelHi: 'स्लाइड डेक' },
};

export function HighYieldResourcesStrip({ subject }: { subject: string }) {
  const resources = useMemo(
    () =>
      ENTRIES.filter(
        (e) =>
          e.subject === subject &&
          (e.artifactType === 'infographic' || e.artifactType === 'table' || e.artifactType === 'deck')
      ),
    [subject]
  );

  if (resources.length === 0) return null;

  return (
    <View style={styles.wrap}>
      <Text style={styles.heading}>उच्च-उपयोगी संसाधन (High-Yield Resources)</Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
        {resources.map((item) => {
          const meta = TYPE_META[item.artifactType as 'infographic' | 'table' | 'deck'];
          const ready = item.status === 'ready';
          return (
            <View key={item.id} style={[styles.card, !ready && styles.cardPending]}>
              <View style={styles.top}>
                <Text style={styles.badge}>{meta.badge}</Text>
                <Text style={[styles.status, ready ? styles.ready : styles.pending]}>
                  {ready ? 'उपलब्ध' : 'अभी निर्यात नहीं हुआ'}
                </Text>
              </View>
              <Text style={styles.title} numberOfLines={2}>{item.titleHi || meta.labelHi}</Text>
              <Text style={styles.path} numberOfLines={1}>{item.localPath}</Text>
            </View>
          );
        })}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { marginBottom: 14 },
  heading: { fontSize: 13, fontWeight: '800', color: COLORS.ink, marginBottom: 8 },
  row: { gap: 10, paddingRight: 4 },
  card: { width: 210, backgroundColor: COLORS.surface, borderRadius: 10, padding: 12, borderWidth: 1, borderColor: COLORS.border },
  cardPending: { backgroundColor: COLORS.slateSoft, borderStyle: 'dashed' },
  top: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 },
  badge: { fontSize: 10, fontWeight: '800', color: COLORS.primary, backgroundColor: COLORS.primarySoft, paddingHorizontal: 6, paddingVertical: 2, borderRadius: 6, overflow: 'hidden' },
  status: { fontSize: 10, fontWeight: '700' },
  ready: { color: COLORS.low },
  pending: { color: COLORS.medium },
  title: { fontSize: 13, fontWeight: '700', color: COLORS.ink, marginBottom: 4 },
  path: { fontSize: 10, color: COLORS.muted },
});
