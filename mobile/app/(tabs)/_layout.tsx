import { Ionicons } from '@expo/vector-icons';
import { Tabs } from 'expo-router';
import React from 'react';
import { COLORS } from '@/theme';

export default function TabLayout() {
  return (
    <Tabs
      screenOptions={{
        tabBarActiveTintColor: COLORS.primary,
        tabBarInactiveTintColor: COLORS.muted,
        tabBarStyle: { backgroundColor: COLORS.surface, borderTopColor: COLORS.border },
        headerStyle: { backgroundColor: COLORS.surface },
        headerTitleStyle: { fontWeight: '800', color: COLORS.ink },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{
          title: 'Dashboard',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="grid-outline" size={size} color={color ? String(color) : COLORS.muted} />
          ),
        }}
      />
      <Tabs.Screen
        name="bank"
        options={{
          title: 'Question Bank',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="book-outline" size={size} color={color ? String(color) : COLORS.muted} />
          ),
        }}
      />
      <Tabs.Screen
        name="mock"
        options={{
          title: 'Mock Exam',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="timer-outline" size={size} color={color ? String(color) : COLORS.muted} />
          ),
        }}
      />
      <Tabs.Screen
        name="audio"
        options={{
          title: 'Audio Revision',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="headset-outline" size={size} color={color ? String(color) : COLORS.muted} />
          ),
        }}
      />
      <Tabs.Screen
        name="study"
        options={{
          title: 'Study Loop',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="rocket-outline" size={size} color={color ? String(color) : COLORS.muted} />
          ),
        }}
      />
      <Tabs.Screen
        name="settings"
        options={{
          title: 'Settings',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="settings-outline" size={size} color={color ? String(color) : COLORS.muted} />
          ),
        }}
      />
    </Tabs>
  );
}
