import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { COLORS } from '@/theme';

interface NcertVerifyBannerProps {
  localCount?: number;
  offlineLabel?: string;
}

export function NcertVerifyBanner({ localCount, offlineLabel }: NcertVerifyBannerProps) {
  return (
    <View style={styles.banner}>
      <Text style={styles.text}>
        NCERT से मिलान करें — AI ऑडियो सारांश में कभी-कभी अतिरिक्त या अलग तथ्य हो सकते हैं।
      </Text>
      {typeof localCount === 'number' || offlineLabel ? (
        <Text style={styles.meta}>
          {offlineLabel ?? `लोकल/ऑफ़लाइन स्थिति: ${localCount ?? 0} ट्रैक मैनिफेस्ट में दर्ज`}
        </Text>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  banner: {
    backgroundColor: COLORS.mediumSoft,
    borderRadius: 10,
    paddingHorizontal: 10,
    paddingVertical: 8,
    marginBottom: 8,
    borderWidth: 1,
    borderColor: COLORS.medium,
  },
  text: { fontSize: 11, fontWeight: '700', color: COLORS.ink, lineHeight: 16 },
  meta: { fontSize: 10, fontWeight: '600', color: COLORS.medium, marginTop: 3 },
});
