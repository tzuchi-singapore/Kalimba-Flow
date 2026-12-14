# Canon in D for a 17-key C kalimba, laid out the way the popular kalimba versions play it:
# Pachelbel's own first-violin line, unchanged, in C (score -2 semitones) in the middle octave,
# slow enough that the famous fast runs become even, playable notes.  1 beat = a 16th of the score.
import json
B=json.load(open('/tmp/canon_bars.json'))
Q=4                                  # one score quarter = 4 app beats
GROUND=[1,5,6,3,4,1,4,5]             # C G A E F C F G (kalimba numbers, low octave)
NUM={1:60,2:62,3:64,4:65,5:67,6:69,7:71}
CH={1:[60,64,67],5:[62,67,71],6:[60,64,69],3:[64,67,71],4:[60,65,69]}   # chord tones near the bottom
def mel(bars,t):
  ev=[]
  for b in bars:
    for m,q in B[str(b)]:
      if m:ev.append((t,q*Q,m-2+12*(m-2<60)))
      t+=q*Q
  return ev,t
def build(level):
  m=[];acc=[]
  # intro: the opening line with a full chord under every note (like the video's first 16 s)
  t=0.0
  for i,(mm,q) in enumerate([x for b in (3,4) for x in B[str(b)]]):
    m.append((t,q*Q,mm-2))
    for x in CH[GROUND[i]]:
      if x<mm-2-2:acc.append((t+0.5*(x==CH[GROUND[i]][1])+1.0*(x==CH[GROUND[i]][2]),q*Q,x))
    t+=q*Q
  bars=[3,4,5,6,7,8,9,10,11,12]+([13,14,15,16,17,18] if level>=5 else [])+[19,20,21,22]
  e,t2=mel(bars,t);m+=e
  # ground under the melody: one low note per ground step (every score quarter);
  # ★4+ adds a second chord tone, as the video does
  k=0;tt=t
  # ★3: one root per bass step.  ★4: root + a chord tone halfway (gentle broken chord).
  # ★5: the full broken chord the video plays with the low tines: root, then chord tones on each 16th.
  pat={3:[(0,0)],4:[(0,0),(2,1)],5:[(0,0),(1,1),(2,2),(3,1)]}[min(level,5)]
  mel_at=lambda a,b:[x for s,q,x in m if s<b-1e-6 and s+q>a+1e-6]
  while tt<t2-1e-6:
    g=GROUND[k%8];r=NUM[g];tones=[r]+[x for x in CH[g] if x>r][:2]
    while len(tones)<3:tones.append(tones[-1]+12 if tones[-1]+12<=72 else tones[-1])
    for off,ix in pat:
      x=tones[ix];a=tt+off;cur=mel_at(a,a+1)
      if cur and min(cur)-x<3:continue          # stay clearly under the melody, never on its tine
      acc.append((a,Q-off,x))
    tt+=Q;k+=1
  # ending: home chord C with the melody on high C
  m.append((t2,8.0,72));acc+= [(t2,8.0,60),(t2+0.5,7.5,64),(t2+1,7,67)]
  return sorted(m),sorted(acc),t2+8
if __name__=='__main__':
  for lv in (3,4,5):
    m,a,end=build(lv);print(lv,'melody',len(m),'range',min(x for *_,x in m),max(x for *_,x in m),'accomp',len(a),'beats',end,'min dur',min(q for _,q,_ in m))
