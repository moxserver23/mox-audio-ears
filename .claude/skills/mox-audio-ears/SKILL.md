---
name: mox-audio-ears
description: Analyze user-selected music locally on CPU, extract candidate notes, render a baseline and compare audio. Use for musical reconstruction experiments.
---
Run scripts/ears.py using the project virtual environment. Never process files not selected by the user. Start with analyze INPUT --out OUTPUT. Inspect report.json and notes.csv. Run render NOTES --out WAV to create an explicitly synthetic baseline. Run compare ORIGINAL RECONSTRUCTION --out REPORT. Treat pitch estimates as monophonic hypotheses, not verified polyphonic transcription. Do not claim to hear audio natively or claim exact reconstruction. Do not overwrite originals. Ask before sending any audio or derived data externally. Report missing instruments, vocals and timing uncertainty. Iterate only when measurements improve; do not confuse spectral similarity with perceptual identity.
