# MOx Audio Ears — v0.1 experimental
Windows CPU-only local audio analysis prototype for Claude Code. Not a native auditory model or full reconstruction engine. No external audio API. Dependencies need initial internet installation. Claude itself is cloud-based.

PowerShell from repository root:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .claude/skills/mox-audio-ears/scripts/ears.py analyze "C:\music\song.wav" --out output
claude
```
Invoke `/mox-audio-ears` in Claude Code. Use WAV initially; compressed format support depends on decoder availability. The current engine estimates beat and dominant pitch, renders a sine-wave baseline and compares numerical errors. It does not separate or recreate instruments or vocals. Future work: CPU source separation, polyphonic transcription, drum articulation, licensed sample rendering, alignment and perceptual evaluation. No fidelity claim until validated on user-selected audio. Keep audio outside Git.
