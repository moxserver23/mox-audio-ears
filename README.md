# MOx Audio Ears
Local CPU reconstruction experiment for Claude Code on Windows. Python 3.11, FFmpeg, FluidSynth and a licensed GM SF2 soundfont required. Initial installation and model download require internet. Audio processing runs locally; Claude Code itself is cloud-based.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .claude/skills/mox-audio-ears/scripts/reconstruct.py 'C:\music\song.wav' --out output\song --soundfont 'C:\sounds\gm.sf2'
```
Output must not exist. Outputs stems, MIDI, sample renders, reconstruction.wav and reconstruction.json. Drums and vocals are retained from separated stems, not recreated. Other stems use approximate GM programs. Gain optimization is numerical, not perceptual listening. Not validated on Windows or real songs; no claim of complete reconstruction. Keep audio outside Git.
