# Offline Audio Revision Setup (NotebookLM MP3s)

Add new NotebookLM Audio Overview MP3 files in **2 steps**:

## Step 1 — Drop the MP3 file
Place your exported MP3 inside the matching subject folder:

```text
mobile/assets/audio/{subject}/your_track_name.mp3
```

Valid `{subject}` folders: `physics`, `chemistry`, `biology`, `maths`, `english`, `hindi`.

## Step 2 — Register it in the manifest & static registry
1. Add one entry to `mobile/assets/audio/audio_manifest.json`:
   ```json
   {
     "id": "phy_ch2_current",
     "subject": "physics",
     "chapter": "Current Electricity",
     "title": "Drift Velocity & Kirchhoff Laws",
     "durationLabel": "09:15",
     "fileKey": "physics/current_electricity.mp3"
   }
   ```
2. Map the exact same `fileKey` to a static `require(...)` in `mobile/src/data/audioRegistry.ts`:
   ```ts
   const AUDIO_ASSETS: Record<string, number> = {
     'physics/current_electricity.mp3': require('../../assets/audio/physics/current_electricity.mp3'),
   };
   ```

Restart Metro (`npx expo start -c`) so the new local MP3 is bundled for 100% offline playback.
