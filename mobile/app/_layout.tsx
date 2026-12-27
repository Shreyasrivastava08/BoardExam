import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import React from 'react';
import { RevisionProvider } from '@/context/RevisionContext';
import { SubjectProvider } from '@/context/SubjectContext';

export default function RootLayout() {
  return (
    <SubjectProvider>
      <RevisionProvider>
        <StatusBar style="dark" />
        <Stack screenOptions={{ headerShown: false }}>
          <Stack.Screen name="(tabs)" />
        </Stack>
      </RevisionProvider>
    </SubjectProvider>
  );
}
