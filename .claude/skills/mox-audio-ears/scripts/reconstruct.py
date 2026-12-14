"""Local reconstruction pipeline. Requires cached Demucs and Basic Pitch models."""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import fftconvolve

def main():
    p=argparse.ArgumentParser()
    p.add_argument('audio',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--soundfont',type=Path,required=True)
    p.add_argument('--fluidsynth',default='fluidsynth')
    a=p.parse_args()
    source=a.audio.resolve()
    out=a.out.resolve()
    if out.exists(): raise FileExistsError('Choose a new output directory')
    if not a.soundfont.is_file(): raise FileNotFoundError(a.soundfont)
    out.mkdir(parents=True)
    subprocess.run([sys.executable,'-m','demucs','-d','cpu','-n','htdemucs_6s','-o',str(out/'stems'),str(source)],check=True)
    from basic_pitch.inference import predict
    from basic_pitch import ICASSP_2022_MODEL_PATH
    import pretty_midi
    stems=out/'stems'/'htdemucs_6s'/source.stem
    sr=44100
    reference,_=librosa.load(str(source),sr=sr,mono=True)
    mix=np.zeros(len(reference))
    report={}
    programs={'bass':33,'guitar':25,'piano':0,'other':48}
    for stem in sorted(stems.glob('*.wav')):
        name=stem.stem
        y,_=librosa.load(str(stem),sr=sr,mono=True)
        if name in ('vocals','drums'):
            report[name]={'status':'retained separated audio, not reconstructed'}
            z=y
        else:
            _,midi,events=predict(str(stem),ICASSP_2022_MODEL_PATH)
            for instrument in midi.instruments:
                instrument.program=programs.get(name,0)
            mid=out/(name+'.mid'); midi.write(str(mid))
            wav=out/(name+'_render.wav')
            subprocess.run([a.fluidsynth,'-ni','-F',str(wav),'-r',str(sr),str(a.soundfont.resolve()),str(mid)],check=True)
            z,_=librosa.load(str(wav),sr=sr,mono=True)
            n=min(len(y),len(z))
            if n and np.any(z[:n]):
                gain=float(np.clip(np.dot(y[:n],z[:n])/(np.dot(z[:n],z[:n])+1e-12),0,4))
                # Compare fitted gain against RMS matching; select by spectral error.
                rms=float(np.clip(np.sqrt(np.mean(y[:n]**2)/(np.mean(z[:n]**2)+1e-12)),0,4))
                target=np.log1p(np.abs(librosa.stft(y[:n])))
                spec=np.abs(librosa.stft(z[:n]))
                candidates=[gain,rms,1.0]
                errors=[float(np.mean(np.abs(target-np.log1p(spec*g)))) for g in candidates]
                best=int(np.argmin(errors)); z=z*candidates[best]
                report[name]={'status':'MIDI approximation','notes':len(events),'gain':candidates[best],'spectral_error':errors[best]}
            else: report[name]={'status':'empty transcription'}
        sf.write(str(out/(name+'_selected.wav')),z,sr)
        n=min(len(z),len(mix)); mix[:n]+=z[:n]
    peak=np.max(np.abs(mix))
    if peak>0.99: mix*=0.99/peak
    sf.write(str(out/'reconstruction.wav'),mix,sr)
    report['mix']={'waveform_rmse':float(np.sqrt(np.mean((reference-mix)**2))),'limitations':'Mono approximation; drums and vocals retained, not recreated. No perceptual identity guarantee.'}
    (out/'reconstruction.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__': main()
