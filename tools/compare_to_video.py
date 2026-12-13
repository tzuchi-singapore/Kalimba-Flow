# Compare two kalimba recordings note-by-note: transcribe both onto the 17 tines, then
# align the sequences (pitch class) and report how much of the reference passage is matched in order.
import sys,numpy as np,librosa
scale=[60,62,64,65,67,69,71,72,74,76,77,79,81,83,84,86,88]
def tr(path,shift,t0=0,t1=1e9):
  y,sr=librosa.load(path,sr=22050);N=4096;H=256
  S=np.abs(librosa.stft(y,n_fft=N,hop_length=H))**2;fr=librosa.fft_frequencies(sr=sr,n_fft=N)
  bands=[(fr>librosa.midi_to_hz(m+shift-.4))&(fr<librosa.midi_to_hz(m+shift+.4)) for m in scale]
  L=np.array([S[b].max(0) for b in bands])
  on=librosa.onset.onset_detect(y=y,sr=sr,hop_length=H,units='frames',delta=0.04,wait=4)
  ev=[]
  for f in on:
    t=f*H/sr
    if not t0<=t<=t1:continue
    pre=L[:,max(f-6,0):max(f-1,1)].mean(1);post=L[:,f+2:f+8].mean(1);inc=post-pre
    if inc.max()<=0:continue
    hit=[scale[i] for i in range(17) if inc[i]>.18*inc.max() and post[i]>2.5*pre[i]]
    if hit:ev.append((t,max(hit)))        # top note = melody
  return ev
def align(ref,mine):
  R,E=len(ref),len(mine);H=np.zeros((E+1,R+1))
  for i in range(1,E+1):
    for j in range(1,R+1):
      s=2 if mine[i-1][1]%12==ref[j-1][1]%12 else -1
      H[i,j]=max(0,H[i-1,j-1]+s,H[i-1,j]-.6,H[i,j-1]-1)
  # count matches on best path
  i,j=np.unravel_index(H.argmax(),H.shape);n=0
  while i>0 and j>0 and H[i,j]>0:
    s=2 if mine[i-1][1]%12==ref[j-1][1]%12 else -1
    if abs(H[i,j]-(H[i-1,j-1]+s))<1e-9:n+=s>0;i-=1;j-=1
    elif abs(H[i,j]-(H[i-1,j]-.6))<1e-9:i-=1
    else:j-=1
  return n
if __name__=='__main__':
  vid=tr('/tmp/v2/a.wav',-2,88,123)       # the video's chorus (the famous runs, bars 19-22)
  print('video chorus notes:',len(vid))
  for name,p in (('OLD simple version (live until now)','/tmp/cn3.wav'),('NEW version','/tmp/cn3new.wav')):
    me=tr(p,0);n=align(vid,me);print(f'{name}: {n}/{len(vid)} of the video chorus notes found in order = {n/len(vid)*100:.0f}%')
  vin=tr('/tmp/v2/a.wav',-2,16,88)
  for name,p in (('OLD','/tmp/cn3.wav'),('NEW','/tmp/cn3new.wav')):
    me=tr(p,0);n=align(vin,me);print(f'{name} vs video opening+middle (16-88s): {n}/{len(vin)} = {n/len(vin)*100:.0f}%')
