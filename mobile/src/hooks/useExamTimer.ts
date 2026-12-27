/**
 * Countdown hook enforcing UPMSP 15-min Reading Time + 180-min Writing Time.
 */
import { useEffect, useState } from 'react';

export type ExamPhase = 'reading' | 'writing' | 'finished';

export function useExamTimer(
  readingMinutes = 15,
  writingMinutes = 180,
  onTimeUp?: () => void
) {
  const [phase, setPhase] = useState<ExamPhase>('reading');
  const [secondsLeft, setSecondsLeft] = useState(readingMinutes * 60);

  useEffect(() => {
    if (phase === 'finished') return;
    const timer = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev > 1) return prev - 1;
        if (phase === 'reading') {
          setPhase('writing');
          return writingMinutes * 60;
        }
        setPhase('finished');
        onTimeUp?.();
        return 0;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [phase, writingMinutes, onTimeUp]);

  const skipReading = () => {
    if (phase === 'reading') {
      setPhase('writing');
      setSecondsLeft(writingMinutes * 60);
    }
  };

  const finishNow = () => {
    setPhase('finished');
    setSecondsLeft(0);
  };

  const mins = Math.floor(secondsLeft / 60);
  const secs = secondsLeft % 60;
  const formatted = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;

  return { phase, secondsLeft, formatted, skipReading, finishNow };
}
