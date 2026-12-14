import argparse, csv, json
from pathlib import Path
import numpy as np
import librosa as l
import soundfile as sf
SR=22050
HOP=256

def load(p):
    y,_=l.load(p,sr=SR,mono=True)
    if not len(y): raise ValueError('Empty audio')
    return y

def write(p,d):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf8')

def analyze(p,out):
    y=load(p); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    h,perc=l.effects.hpss(y)
    tempo,beats=l.beat.beat_track(y=perc,sr=SR,hop_length=HOP)
    f,v,prob=l.pyin(h,fmin=l.note_to_hz('C2'),fmax=l.note_to_hz('C7'),sr=SR,hop_length=HOP)
    notes=np.full(len(f),-1,dtype=int); valid=np.isfinite(f)&v; notes[valid]=np.rint(l.hz_to_midi(f[valid])).astype(int)
    with (out/'notes.csv').open('w',newline='') as file:
        w=csv.writer(file); w.writerow(['start','end','midi','confidence']); i=0
        while i<len(notes):
            j=i+1
            while j<len(notes) and notes[j]==notes[i]: j+=1
            if notes[i]>=0 and j-i>=4: w.writerow([i*HOP/SR,min(j*HOP/SR,len(y)/SR),int(notes[i]),float(np.mean(prob[i:j]))])
            i=j
    write(out/'report.json',{'duration':len(y)/SR,'tempo_candidate':float(np.asarray(tempo).ravel()[0]),'beats_seconds':l.frames_to_time(beats,sr=SR,hop_length=HOP).tolist(),'limitations':'Mono dominant pitch only; no instrument or vocal reconstruction'})

def render(p,out):
    with open(p,newline='') as f: rows=list(csv.DictReader(f))
    y=np.zeros(max(1,int(max((float(r['end']) for r in rows),default=0)*SR)+1))
    for r in rows:
        a,b=int(float(r['start'])*SR),int(float(r['end'])*SR); t=np.arange(b-a)/SR
        if not len(t): continue
        freq=l.midi_to_hz(int(r['midi'])); env=np.minimum(1,np.minimum(t/.015,(t[-1]-t)/.025)); y[a:b]+=.2*env*np.sin(2*np.pi*freq*t)
    Path(out).parent.mkdir(parents=True,exist_ok=True); sf.write(out,y,SR)

def compare(a,b,out):
    x,y=load(a),load(b); n=max(len(x),len(y)); x=np.pad(x,(0,n-len(x))); y=np.pad(y,(0,n-len(y)))
    X=np.abs(l.stft(x)); Y=np.abs(l.stft(y)); write(out,{'waveform_rmse':float(np.sqrt(np.mean((x-y)**2))),'log_spectral_mae':float(np.mean(np.abs(np.log1p(X)-np.log1p(Y)))),'limitations':'No alignment or perceptual score; lower errors do not prove musical fidelity'})

if __name__=='__main__':
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True)
    for cmd in ['analyze','render','compare']:
        q=s.add_parser(cmd); q.add_argument('input');
        if cmd=='compare': q.add_argument('other')
        q.add_argument('--out',required=True)
    a=p.parse_args(); {'analyze':lambda:analyze(a.input,a.out),'render':lambda:render(a.input,a.out),'compare':lambda:compare(a.input,a.other,a.out)}[a.cmd]()
