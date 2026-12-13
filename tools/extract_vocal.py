import sys,numpy as np,librosa,soundfile as sf
d=sys.argv[1];src=sys.argv[2]
y,sr=librosa.load(src,sr=22050,mono=False);L,R=y
n=2048;hop=256
SL=librosa.stft(L,n_fft=n,hop_length=hop);SR=librosa.stft(R,n_fft=n,hop_length=hop)
sim=2*np.abs(SL*np.conj(SR))/(np.abs(SL)**2+np.abs(SR)**2+1e-12)
pan=np.abs(np.abs(SL)-np.abs(SR))/(np.abs(SL)+np.abs(SR)+1e-12)
C=(SL+SR)/2*(sim**8)*(1-pan)**8;del SL,SR
c=librosa.istft(C,hop_length=hop,length=len(L))
h=librosa.effects.harmonic(c,margin=3)
H=librosa.stft(h,n_fft=n,hop_length=hop);fr=librosa.fft_frequencies(sr=sr,n_fft=n)
H[(fr<130)|(fr>4000)]=0;v=librosa.istft(H,hop_length=hop,length=len(L))
sf.write(d+'/vox.wav',v/np.max(np.abs(v))*0.9,sr)
f0,vf,vp=librosa.pyin(v,fmin=110,fmax=1100,sr=sr,frame_length=2048,hop_length=hop)
np.savez(d+'/pitch2.npz',f0=f0,vp=vp,hop=hop,sr=sr)
on=librosa.onset.onset_strength(y=v,sr=sr,hop_length=hop);np.save(d+'/onset.npy',on)
t,_=librosa.beat.beat_track(y=(L+R)/2,sr=sr,hop_length=hop);print('tempo',t)
