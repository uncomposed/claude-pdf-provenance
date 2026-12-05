"""Render an essay markdown file to MP3 with Kokoro, plus a one-episode RSS feed.

Usage: .venv/bin/python render.py <essay.md> <slug> <public-base-url> [voice]
Writes out/<slug>/<slug>.mp3, out/<slug>/<slug>.txt (exact words spoken), out/<slug>/feed.rss.
"""
import re, subprocess, sys, html
from email.utils import formatdate
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

SAY_AS = {  # written form -> spoken form, applied as whole words
    "AGI MAD": "A.G.I. mad", "MAD": "mad", "FPGAs": "F.P.G.A.s",
    "A2/AD": "A2 A.D.", "HAL 9000'd": "HAL nine-thousanded",
}


def speakable(md: str) -> tuple[str, list[str]]:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    md = md.split("\n## Footnotes")[0]
    title, paras = None, []
    for block in re.split(r"\n\s*\n", md):
        b = block.strip()
        if not b or b.startswith("Draft ") or b == "* * *":
            continue
        b = re.sub(r"\[\^?\d+\]", "", b)
        b = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b)
        b = b.replace("`", "").replace("**", "").replace("*", "")
        for k, v in SAY_AS.items():
            b = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", v, b)
        if b.startswith("# "):
            title = b[2:].strip()
            continue
        if b.startswith("## "):
            b = b[3:].strip() + "."
        paras.append(" ".join(b.split()))
    return title, paras


def main():
    src, slug, base = sys.argv[1], sys.argv[2], sys.argv[3].rstrip("/")
    voice = sys.argv[4] if len(sys.argv) > 4 else "am_michael"
    title, paras = speakable(Path(src).read_text())
    out = Path("out") / slug
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{slug}.txt").write_text(title + "\n\n" + "\n\n".join(paras) + "\n")

    pipe = KPipeline(lang_code="a")
    sr, chunks = 24000, []
    pause = lambda s: np.zeros(int(sr * s), dtype=np.float32)
    for i, p in enumerate([title] + paras):
        for _, _, audio in pipe(p, voice=voice, speed=1.0):
            chunks.append(audio.numpy())
        chunks.append(pause(1.2 if i == 0 else 0.7))
    wav = out / f"{slug}.wav"
    sf.write(wav, np.concatenate(chunks), sr)
    mp3 = out / f"{slug}.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ac", "1",
                    "-b:a", "64k", "-metadata", f"title={title}",
                    "-metadata", "artist=Cole Miller", str(mp3)], check=True)
    wav.unlink()
    secs = int(sum(len(c) for c in chunks) / sr)
    size = mp3.stat().st_size
    t = html.escape(title)
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
<channel>
  <title>{t}</title>
  <link>{base}/</link>
  <language>en-us</language>
  <description>An essay by Cole Miller, read by a synthetic voice (Kokoro, voice {voice}).</description>
  <itunes:author>Cole Miller</itunes:author>
  <item>
    <title>{t}</title>
    <description>Read by a synthetic voice (Kokoro). Footnotes and links are left out of the audio.</description>
    <enclosure url="{base}/{slug}.mp3" length="{size}" type="audio/mpeg"/>
    <guid isPermaLink="false">{slug}</guid>
    <pubDate>{formatdate(usegmt=True)}</pubDate>
    <itunes:duration>{secs}</itunes:duration>
  </item>
</channel>
</rss>
"""
    (out / "feed.rss").write_text(feed)
    print(f"{slug}: {secs // 60}m{secs % 60:02d}s, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
