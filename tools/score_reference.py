import sys,json,numpy as np,librosa;sys.path.insert(0,'/tmp')
bars={int(k):v for k,v in json.load(open('/tmp/canon_bars.json')).items()}
sr=22050
# the real thing: cello ground (D A B F# G D G A per bar pair) + violins I, II, III entering 2 bars apart (it is a canon)
GROUND_D=[50,45,47,42,43,38,43,45]
v1=[];t=8.0
for b in range(3,19):
  for m,q in bars[b]:
    if m is not None:v1.append((t,q,m))
    t+=q
END=72.0
ref=[(i*1.0,1.0,GROUND_D[i%8]) for i in range(int(END))]
for d in (0,8,16):ref+=[(t+d,q,m) for t,q,m in v1 if t+d<END]
def synth(ev,bpm=72,end=END):
  sec=60/bpm;n=int((end*sec+2)*sr);y=np.zeros(n)
  for t,q,m in ev:
    if t>=end:continue
    f=440*2**((m-69)/12);i0=int(t*sec*sr);L=min(n-i0,int(max(q*sec,0.4)*sr*1.6));tt=np.arange(L)/sr
    y[i0:i0+L]+=np.sin(2*np.pi*f*tt)*np.exp(-tt*2)*.3
  return y
def beatchroma(y,bpm=72,end=END):
  C=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=512);fr=512/sr;sec=60/bpm
  out=[]
  for k in range(int(end)):
    a,b=int(k*sec/fr),int((k+1)*sec/fr);v=C[:,a:b].mean(1);out.append(v/(np.linalg.norm(v)+1e-9))
  return np.array(out)
R=beatchroma(synth(ref))
def score(ev):            # ev in C (kalimba) -> compare in D
  X=beatchroma(synth([(t,q,m+2) for t,q,m in ev]))
  s=(X*R).sum(1);return round(float(s.mean()),3),s
