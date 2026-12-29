import React, { useMemo, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import artifactsManifest from '../../../assets/artifacts_manifest.json';
import { useSubject } from '@/context/SubjectContext';
import type { ArtifactManifestEntry, MindMapNode } from '@/types/v2Upgrades';
import { COLORS } from '@/theme';

const ENTRIES = artifactsManifest as ArtifactManifestEntry[];
const SUBJECT_SLUGS = ['physics', 'chemistry', 'biology', 'maths', 'english', 'hindi'];

function TreeBranch({ node, depth = 0 }: { node: MindMapNode; depth?: number }) {
  const [open, setOpen] = useState(depth < 1);
  const hasKids = (node.children?.length ?? 0) > 0;
  return (
    <View style={{ marginLeft: depth * 12, marginTop: 4 }}>
      <Pressable onPress={() => hasKids && setOpen((o) => !o)} style={styles.nodeRow}>
        <Text style={styles.nodeBullet}>{hasKids ? (open ? '▾' : '▸') : '•'}</Text>
        <Text style={styles.nodeTitle}>{node.title}</Text>
      </Pressable>
      {open && node.children?.map((child) => <TreeBranch key={child.id} node={child} depth={depth + 1} />)}
    </View>
  );
}

export function MindMapTreeCard({ nodes }: { nodes?: MindMapNode[] }) {
  const { activeSlug } = useSubject();
  const [selected, setSelected] = useState<string>(activeSlug);
  const [expanded, setExpanded] = useState(false);

  const entry = useMemo(
    () => ENTRIES.find((e) => e.subject === selected && e.artifactType === 'mindmap'),
    [selected]
  );

  const isReady = entry?.status === 'ready';

  return (
    <View style={styles.card}>
      <View style={styles.header}>
        <Text style={styles.title}>माइंड मैप (Mind Map Tree)</Text>
        <Text style={[styles.badge, isReady ? styles.readyBadge : styles.pendingBadge]}>
          {isReady ? 'उपलब्ध' : 'pending_export'}
        </Text>
      </View>

      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
        {SUBJECT_SLUGS.map((slug) => (
          <Pressable
            key={slug}
            onPress={() => {
              setSelected(slug);
              setExpanded(false);
            }}
            style={[styles.chip, selected === slug && styles.chipActive]}
          >
            <Text style={[styles.chipText, selected === slug && styles.chipTextActive]}>
              {slug.toUpperCase()}
            </Text>
          </Pressable>
        ))}
      </ScrollView>

      {isReady ? (
        <View style={styles.body}>
          <Pressable onPress={() => setExpanded((e) => !e)} style={styles.toggleRow}>
            <Text style={styles.toggleText}>{entry?.titleHi}</Text>
            <Text style={styles.toggleIcon}>{expanded ? '▴' : '▾'}</Text>
          </Pressable>
          {expanded && (
            <View style={styles.treeBox}>
              {nodes && nodes.length > 0 ? (
                nodes.map((n) => <TreeBranch key={n.id} node={n} />)
              ) : (
                <Text style={styles.note}>फ़ाइल तैयार: {entry?.localPath}</Text>
              )}
            </View>
          )}
        </View>
      ) : (
        <View style={styles.pendingBox}>
          <Text style={styles.pendingTitle}>{entry?.titleHi ?? `${selected} माइंड मैप`}</Text>
          <Text style={styles.pendingNote}>
            इस विषय का माइंड मैप JSON अभी निर्यात नहीं हुआ है। निर्यात करने के लिए चलाएँ:
          </Text>
          <Text style={styles.cmd}>python tools/notebook_export/cli.py --subject {selected}</Text>
          {entry?.localPath ? <Text style={styles.path}>पथ: {entry.localPath}</Text> : null}
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  title: { fontSize: 15, fontWeight: '800', color: COLORS.ink },
  badge: { fontSize: 10, fontWeight: '700', paddingHorizontal: 8, paddingVertical: 3, borderRadius: 10, overflow: 'hidden' },
  readyBadge: { backgroundColor: COLORS.lowSoft, color: COLORS.low },
  pendingBadge: { backgroundColor: COLORS.mediumSoft, color: COLORS.medium },
  chips: { marginBottom: 10 },
  chip: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 14, backgroundColor: COLORS.slateSoft, marginRight: 6 },
  chipActive: { backgroundColor: COLORS.primary },
  chipText: { fontSize: 11, fontWeight: '700', color: COLORS.ink },
  chipTextActive: { color: COLORS.surface },
  body: { backgroundColor: COLORS.bg, borderRadius: 8, padding: 10 },
  toggleRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  toggleText: { fontSize: 13, fontWeight: '700', color: COLORS.ink },
  toggleIcon: { fontSize: 14, color: COLORS.primary },
  treeBox: { marginTop: 8 },
  nodeRow: { flexDirection: 'row', alignItems: 'flex-start', gap: 6 },
  nodeBullet: { fontSize: 12, color: COLORS.primary, fontWeight: '700' },
  nodeTitle: { fontSize: 12, color: COLORS.ink, flex: 1 },
  pendingBox: { backgroundColor: COLORS.mediumSoft, borderRadius: 8, padding: 10 },
  pendingTitle: { fontSize: 13, fontWeight: '700', color: COLORS.ink, marginBottom: 4 },
  pendingNote: { fontSize: 12, color: COLORS.muted, marginBottom: 4 },
  cmd: { fontSize: 11, fontWeight: '700', color: COLORS.primary, backgroundColor: COLORS.surface, padding: 6, borderRadius: 6, marginBottom: 4 },
  path: { fontSize: 11, color: COLORS.muted },
  note: { fontSize: 12, color: COLORS.muted },
});
