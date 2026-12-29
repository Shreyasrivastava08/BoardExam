import React, { useMemo, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import languageDrillsData from '@/data/languageDrills.json';
import type { LanguageDrillItem } from '@/types/v2Upgrades';
import { COLORS } from '@/theme';

const ALL_DRILLS = languageDrillsData as LanguageDrillItem[];

export function LanguageDrillsCard() {
  const [subject, setSubject] = useState<'101-Hindi' | '117-English'>('101-Hindi');
  const [category, setCategory] = useState<string>('All');
  const [openIds, setOpenIds] = useState<Record<string, boolean>>({});

  const subjectItems = useMemo(() => ALL_DRILLS.filter((d) => d.subject === subject), [subject]);
  const categories = useMemo(
    () => ['All', ...Array.from(new Set(subjectItems.map((i) => i.category)))],
    [subjectItems]
  );
  const visible = useMemo(
    () => subjectItems.filter((i) => category === 'All' || i.category === category),
    [subjectItems, category]
  );

  const switchSubject = (next: '101-Hindi' | '117-English') => {
    setSubject(next);
    setCategory('All');
    setOpenIds({});
  };

  return (
    <View style={styles.card}>
      <Text style={styles.title}>भाषा विशेष ड्रिल्स (हिन्दी / English)</Text>
      <Text style={styles.sub}>संस्कृत अनुवाद (14 अंक), रस/छन्द/अलंकार एवं Flamingo/Vistas व Letter</Text>

      <View style={styles.tabs}>
        <Pressable
          onPress={() => switchSubject('101-Hindi')}
          style={[styles.tab, subject === '101-Hindi' && styles.tabActive]}
        >
          <Text style={[styles.tabText, subject === '101-Hindi' && styles.tabTextActive]}>
            हिन्दी (14+ अंक)
          </Text>
        </Pressable>
        <Pressable
          onPress={() => switchSubject('117-English')}
          style={[styles.tab, subject === '117-English' && styles.tabActive]}
        >
          <Text style={[styles.tabText, subject === '117-English' && styles.tabTextActive]}>
            English (Lit &amp; Letter)
          </Text>
        </Pressable>
      </View>

      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips}>
        {categories.map((cat) => (
          <Pressable
            key={cat}
            onPress={() => setCategory(cat)}
            style={[styles.chip, category === cat && styles.chipActive]}
          >
            <Text style={[styles.chipText, category === cat && styles.chipTextActive]}>{cat}</Text>
          </Pressable>
        ))}
      </ScrollView>

      {visible.slice(0, 4).map((item) => {
        const open = !!openIds[item.id];
        return (
          <View key={item.id} style={styles.item}>
            <View style={styles.itemHeader}>
              <Text style={styles.cat}>{item.category}</Text>
              {item.marksHint ? <Text style={styles.marks}>{item.marksHint}</Text> : null}
            </View>
            <Text style={styles.prompt}>{item.prompt}</Text>
            <Pressable onPress={() => setOpenIds((p) => ({ ...p, [item.id]: !p[item.id] }))}>
              <Text style={styles.toggle}>{open ? 'उत्तर/टेम्पलेट छिपाएँ' : 'उत्तर/टेम्पलेट देखें'}</Text>
            </Pressable>
            {open ? (
              <View style={styles.ansBox}>
                <Text style={styles.ans}>{item.answer}</Text>
                {item.checklist?.map((c, idx) => (
                  <Text key={idx} style={styles.check}>• {c}</Text>
                ))}
              </View>
            ) : null}
          </View>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: COLORS.surface, borderRadius: 12, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border },
  title: { fontSize: 15, fontWeight: '800', color: COLORS.ink },
  sub: { fontSize: 11, color: COLORS.muted, marginTop: 2, marginBottom: 8 },
  tabs: { flexDirection: 'row', gap: 8, marginBottom: 8 },
  tab: { flex: 1, paddingVertical: 7, borderRadius: 8, backgroundColor: COLORS.slateSoft, alignItems: 'center' },
  tabActive: { backgroundColor: COLORS.primary },
  tabText: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  tabTextActive: { color: COLORS.surface },
  chips: { marginBottom: 8 },
  chip: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 14, backgroundColor: COLORS.bg, marginRight: 6, borderWidth: 1, borderColor: COLORS.border },
  chipActive: { backgroundColor: COLORS.low },
  chipText: { fontSize: 11, fontWeight: '600', color: COLORS.ink },
  chipTextActive: { color: COLORS.surface },
  item: { backgroundColor: COLORS.bg, borderRadius: 8, padding: 10, marginBottom: 8 },
  itemHeader: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 4 },
  cat: { fontSize: 11, fontWeight: '700', color: COLORS.primary },
  marks: { fontSize: 11, fontWeight: '700', color: COLORS.medium },
  prompt: { fontSize: 13, fontWeight: '600', color: COLORS.ink, marginBottom: 6 },
  toggle: { fontSize: 12, fontWeight: '700', color: COLORS.primary },
  ansBox: { backgroundColor: COLORS.surface, borderRadius: 6, padding: 8, marginTop: 6, borderWidth: 1, borderColor: COLORS.border },
  ans: { fontSize: 12, color: COLORS.ink, marginBottom: 4 },
  check: { fontSize: 11, color: COLORS.low, fontWeight: '600' },
});
