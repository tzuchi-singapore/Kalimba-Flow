import numpy as np,librosa
from scipy.ndimage import median_filter
FR=256/22050
def load(d):
  z=np.load(f'{d}/pitch2.npz');f0=z['f0'];vp=z['vp'];M=12*np.log2(f0/440)+69
  M[(vp<.35)]=np.nan
  on=np.load(f'{d}/onset.npy');on=on/np.percentile(on,99.5)
  return M,on
def octfix(M):
  M=M.copy();v=~np.isnan(M);idx=np.where(v)[0]
  if not len(idx):return M
  W=int(2.0/FR)
  for i in idx:
    lo,hi=max(0,i-W),min(len(M),i+W);seg=M[lo:hi];seg=seg[~np.isnan(seg)]
    med=np.median(seg)
    while M[i]-med>7.5:M[i]-=12
    while med-M[i]>7.5:M[i]+=12
  return M
def consensus(M,a,b,offs):
  n=int((b-a)/FR);i0=int(a/FR);out=np.full(n,np.nan)
  R=np.array([M[int((a+o)/FR):int((a+o)/FR)+n] for o in offs if int((a+o)/FR)+n<=len(M)])
  for k in range(n):
    v=R[:,k];v=v[~np.isnan(v)]
    if not len(v):continue
    ref=v[0]
    v=np.array([x+12*round((ref-x)/12) for x in v])
    out[k]=np.median(v)
  return out
def segment(Mseg,on_seg,t0,scale):
  S=median_filter(np.nan_to_num(Mseg,nan=-1),size=5);S[S<0]=np.nan
  notes=[];cur=None
  def close():
    if cur and (cur['i1']-cur['i0'])*FR>=.07:notes.append(dict(cur))
  for i,m in enumerate(S):
    if np.isnan(m):
      close();cur=None;continue
    if cur is None:cur={'i0':i,'i1':i,'v':[m]};continue
    med=np.median(cur['v'][-8:]);dur=(i-cur['i0'])*FR
    peak=on_seg[i]>.45 and on_seg[i]>=on_seg[max(0,i-3):i+4].max()
    if abs(m-med)>.6 or (peak and dur>=.12):
      close();cur={'i0':i,'i1':i,'v':[m]}
    else:cur['v'].append(m);cur['i1']=i
  close()
  out=[]
  for n in notes:
    p=float(np.median(n['v']));r=int(round(p))
    if r%12 not in scale:   # snap to the key's notes
      c=[r-1,r+1];c=[x for x in c if x%12 in scale];r=min(c,key=lambda x:abs(x-p))
    out.append([t0+n['i0']*FR,t0+(n['i1']+1)*FR,r])
  # merge same pitch notes split by a tiny glitch (no onset between them)
  mg=[]
  for n in out:
    if mg and mg[-1][2]==n[2] and n[0]-mg[-1][1]<.05:
      i=int((n[0]-t0)/FR)
      if on_seg[max(0,i-2):i+3].max()<.45:mg[-1][1]=n[1];continue
    mg.append(n)
  return mg
def transcribe(d,sections,scale,cons=None):
  M,on=load(d);M=octfix(M);allnotes=[]
  for a,b in sections:
    i0,i1=int(a/FR),int(b/FR);seg=M[i0:i1].copy()
    if cons:
      for (ca,cb,offs) in cons:
        if ca<b and cb>a:
          c=consensus(M,ca,cb,offs);s0=int((max(a,ca)-a)/FR);c0=int((max(a,ca)-ca)/FR);n=min(len(seg)-s0,len(c)-c0,int((min(b,cb)-max(a,ca))/FR))
          seg[s0:s0+n]=np.where(np.isnan(c[c0:c0+n]),seg[s0:s0+n],c[c0:c0+n])
    allnotes+=segment(seg,on[i0:i1],a,scale)
  return allnotes
def score(d,notes,sections):
  M,_=load(d);M=octfix(M);T=np.arange(len(M))*FR;ok=tot=0
  starts=np.array([n[0] for n in notes]);
  for a,b in sections:
    for i in np.where((T>=a)&(T<b)&~np.isnan(M))[0]:
      t=T[i];k=np.searchsorted(starts,t,side='right')-1
      if k<0:continue
      n=notes[k]
      if t>n[1]+.25:continue
      tot+=1;ok+=abs(((M[i]-n[2])+6)%12-6)<.75
    # unvoiced/rest frames are ignored
  return ok/max(1,tot)

def beatgrid(d):
  import librosa
  y,sr=librosa.load(f'{d}/in.wav',sr=22050)
  tempo,b=librosa.beat.beat_track(y=y,sr=sr,hop_length=256)
  bt=librosa.frames_to_time(b,sr=sr,hop_length=256)
  return float(np.atleast_1d(tempo)[0]),bt
def clean(notes):
  # drop isolated blips: very short and far from both neighbours
  out=[]
  for i,n in enumerate(notes):
    d=n[1]-n[0];pv=notes[i-1][2] if i else n[2];nx=notes[i+1][2] if i+1<len(notes) else n[2]
    if d<.1 and abs(n[2]-pv)>4 and abs(n[2]-nx)>4:continue
    out.append(n)
  return out
def to_tab(notes,bt,shift,sub=4,maxrest=2.0):
  DEG={0:'1',2:'2',4:'3',5:'4',7:'5',9:'6',11:'7'}
  # beat position (in beats) of any time, using the song's own beat grid (keeps its tempo feel)
  if len(bt)>2 and bt[1]-bt[0]<0.55:bt=bt[::2]          # tracker often counts eighths at slow tempos
  def pos(t):return float(np.interp(t,bt,np.arange(len(bt)),left=(t-bt[0])/(bt[1]-bt[0]),right=len(bt)-1+(t-bt[-1])/(bt[-1]-bt[-2])))
  q=lambda x:round(x*sub)/sub
  P=[[q(pos(a)),q(pos(b)),m] for a,b,m in notes]
  # unique onsets, in order
  ev=[];last=-1e9
  for a,b,m in P:
    if a<=last:a=last+1/sub
    ev.append([a,max(b,a+1/sub),m]);last=a
  toks=[]
  def nm(m):
    m+=shift
    while m>88:m-=12
    while m<60:m+=12
    return DEG[m%12]+"'"*((m-60)//12)
  for i,(a,b,m) in enumerate(ev):
    nxt=ev[i+1][0] if i+1<len(ev) else b
    span=nxt-a;dur=min(span,max(b-a,1/sub))
    if span-dur>=.5:
      toks.append(f"{nm(m)}:{dur:g}");toks.append(f"0:{min(span-dur,maxrest):g}")
    else:toks.append(f"{nm(m)}:{span:g}")
  return ' '.join(toks),len(ev),60/np.median(np.diff(bt))
