"""split vo_full.* into vo_N.wav per lines.json line using faster-whisper word timestamps; writes words.json"""
import json, subprocess, numpy as np, sys, re
from faster_whisper import WhisperModel
src = sys.argv[1]; L = json.load(open('lines.json'))['lines']; SR = 16000
def load(p, sr=SR):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True); return np.frombuffer(r.stdout,np.float32)
a = load(src)
m = WhisperModel('small', device='cpu', compute_type='int8')
segs, _ = m.transcribe(a, language='en', word_timestamps=True)
ws = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
json.dump(ws, open('words.json','w'))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
print('ASR:', ' '.join(w for w,_,_ in ws))
# assign words to lines by cumulative word counts of the script
counts = [len(l.split()) for l in L]; i = 0; bounds = []
for n in counts:
    seg = ws[i:i+n]; bounds.append((seg[0][1], seg[-1][2], ' '.join(w for w,_,_ in seg))); i += n
print('script words', sum(counts), 'asr words', len(ws))
for k,(s,e,t) in enumerate(bounds):
    s0 = max(0, s - 0.06) if k == 0 else (bounds[k-1][1] + s) / 2
    e0 = (e + bounds[k+1][0]) / 2 if k + 1 < len(bounds) else e + 0.25
    s0 = max(s0, s - 0.15); e0 = min(e0, e + 0.2)
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ss',f'{s0:.3f}','-to',f'{e0:.3f}','-af','afade=t=in:d=0.02,areverse,afade=t=in:d=0.03,areverse','-ar','44100',f'vo_{k}.wav'],check=True)
    print(k, round(s0,2), round(e0,2), round(e0-s0,2), '|', t, '|', L[k])
