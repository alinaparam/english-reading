# Chatterbox: python gen_phrases.py -> articles/outlast-trials/audio/ph1..N.mp3 + phrases.json
import os, re, json, subprocess, importlib.util, torch, torchaudio
from chatterbox.tts import ChatterboxTTS
ROOT = os.path.dirname(os.path.abspath(__file__)); REF = r'C:\Users\avvbo\OneDrive\Рабочий стол\Voice samples\_refs\af_heart.wav'
TEMPO = 1.2
s = importlib.util.spec_from_file_location('s', os.path.join(ROOT, 'shadow_src', 'outlast_phrases.py')); M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
A = os.path.join(ROOT, 'articles', 'outlast-trials', 'audio'); os.makedirs(A, exist_ok=True)
m = ChatterboxTTS.from_pretrained(device='cuda')
def pieces(t):
    bits = re.split(r'(?<=,)\s+', t); out, cur = [], ''
    for b in bits:
        if cur and len(cur) + len(b) > 140: out.append(cur); cur = b
        else: cur = (cur + ' ' + b).strip()
    if cur: out.append(cur)
    return out
info = []
for i, t in enumerate(M.PHRASES, 1):
    out0 = os.path.join(A, f'ph{i}.mp3')
    if os.path.exists(out0):
        d0 = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out0], capture_output=True, text=True).stdout); info.append({'text': t, 'file': f'ph{i}.mp3', 'dur': round(d0, 1)}); continue
    wavs = []
    for p in pieces(t):
        w = m.generate(p, exaggeration=0.65, cfg_weight=0.45, audio_prompt_path=REF).cpu(); wavs += [w, torch.zeros(1, int(m.sr * 0.06))]
    raw = os.path.join(A, f'_r{i}.wav'); torchaudio.save(raw, torch.cat(wavs, dim=1), m.sr)
    out = os.path.join(A, f'ph{i}.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', f'atempo={TEMPO},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5', '-ar', '24000', '-ac', '1', '-b:a', '64k', out]); os.remove(raw)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
    info.append({'text': t, 'file': f'ph{i}.mp3', 'dur': round(d, 1)}); print('ok', i, round(d, 1), flush=True)
json.dump(info, open(os.path.join(A, 'phrases.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('ALL DONE', flush=True)
