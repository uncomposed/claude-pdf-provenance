"""Render text with Chatterbox, a paragraph and then sentence chunks at a time.

Usage: .venv/bin/python render_cb.py <spoken.txt> <out.wav> [reference.wav] [max_paragraphs]
spoken.txt is the exact-words file render.py writes (title, blank line, paragraphs).
"""
import gc, re, sys, time
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from chatterbox.tts import ChatterboxTTS

src, out = sys.argv[1], sys.argv[2]
ref = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
limit = int(sys.argv[4]) if len(sys.argv) > 4 else None

device = "mps" if torch.backends.mps.is_available() else "cpu"
_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": torch.device(device)})
model = ChatterboxTTS.from_pretrained(device=device)
if ref:
    model.prepare_conditionals(ref, exaggeration=0.5)

paras = [p.strip() for p in open(src).read().split("\n\n") if p.strip()]
if limit:
    paras = paras[:limit]


def chunks(p, cap=280):
    sents, cur = re.split(r"(?<=[.!?])\s+", p), ""
    for s in sents:
        if cur and len(cur) + len(s) > cap:
            yield cur
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        yield cur


sr, t0 = model.sr, time.time()
cache = Path(out).with_suffix(".parts")
cache.mkdir(exist_ok=True)
for i, p in enumerate(paras):
    part = cache / f"{i:03d}.wav"
    if part.exists():
        continue
    pieces = []
    for c in chunks(p):
        with torch.inference_mode():
            wav = model.generate(c, exaggeration=0.5, cfg_weight=0.5)
        pieces.append(wav.squeeze(0).cpu().numpy())
        pieces.append(np.zeros(int(sr * 0.25), dtype=np.float32))
        del wav
        gc.collect()
        if device == "mps":
            torch.mps.empty_cache()
    pieces.append(np.zeros(int(sr * (1.0 if i == 0 else 0.5)), dtype=np.float32))
    sf.write(part, np.concatenate(pieces), sr)
    print(f"para {i + 1}/{len(paras)}  {time.time() - t0:.0f}s", flush=True)
audio = np.concatenate([sf.read(cache / f"{i:03d}.wav", dtype="float32")[0] for i in range(len(paras))])
sf.write(out, audio, sr)
print(f"done: {len(audio) / sr:.0f}s of audio in {time.time() - t0:.0f}s")
