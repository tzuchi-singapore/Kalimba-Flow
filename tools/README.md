# Kalimba Flow — song quality checks

Every song added to the app should pass a "does it sound like the real song" check before it ships.

## 1. Songs from a recording (Universe Love Songs)
1. `extract_vocal.py <dir> <dir>/in.wav` pulls the centre (vocal) channel and tracks its pitch.
2. `transcribe_vocal.py` turns the sung pitch into notes (new note on each pitch change or new syllable),
   snaps them to the song's key and places them on the song's own beat grid.
3. Score = share of sung moments where the tab plays the same note (octave-agnostic), measured on the tab
   *as played back*. Target: ≥ 85%. If the later repeats of a chorus sing a different line, use the first time only.

## 2. Pieces with a score (Canon in D, classics)
1. Render the full original (all parts) as the reference — `score_reference.py` does this for Pachelbel's Canon
   (cello ground + violins I, II, III entering two bars apart, from the Mutopia edition, CC BY 4.0).
2. Record the app playing the song (`record_app.py <song id> <level> <seconds>`), shift to the original key,
   and compare harmony beat by beat (chroma similarity). Canon: old 0.71 → new 0.84 (★1), 0.88 (★3), 0.90 (★5).
3. Lesson from Canon: the recognisable sound is the **bass line under the melody**, not the melody alone.
   Keep it at every level; simplify the melody instead.

## Rules of thumb
- Fit the whole tune on the 17 tines (C4–E6); lift only the few notes that fall outside, never whole phrases at random.
- Use the song's real chord progression for bass notes (`chords:` or a separate `bass:` line).
- Always listen to an app recording at ★3 before publishing.

## Lesson from Canon in D (Dec 2026)
- A harmony score alone is not enough. Also check the melody line: keep the composer's melody in one register
  (no octave jumps mid-phrase); only single notes below the lowest tine move up an octave.
- Popular kalimba versions of classical pieces keep the real melody unchanged and simply play it slower, so fast
  runs become even notes, with one low chord tone per bass step underneath.
- `compare_to_video.py` transcribes a reference kalimba video and our Auto-play recording onto the 17 tines and
  reports how many of the reference notes we play in the same order. Use it on any new song that has a reference.
