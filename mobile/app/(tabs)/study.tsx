import React from 'react';
import { router } from 'expo-router';
import { DailyLoopScreen } from '@/screens/DailyLoopScreen';

export default function StudyTab() {
  return (
    <DailyLoopScreen
      onOpenDrill={() => router.push('/drill')}
      onOpenMock={() => router.push('/(tabs)/mock')}
      onOpenDoubt={() => router.push('/doubt')}
    />
  );
}
