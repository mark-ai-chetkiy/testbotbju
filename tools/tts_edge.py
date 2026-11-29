"""Озвучка через Edge TTS: голос ru-RU-SvetlanaNeural, как в российском TikTok.

Голос ускорен на +12% — так он ближе к ритму TikTok и короче по времени.
Ключ не нужен; edge_tts 7.4+ нужен для обхода 403.
"""
import asyncio
import os
import re
import shutil
import subprocess
import tempfile

import edge_tts
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = "ru-RU-SvetlanaNeural"
RATE = "+12%"


def _chunks(text: str):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


async def _save_chunk(text: str, path: str) -> bool:
    for attempt in range(6):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
            if os.path.getsize(path) > 1000:
                return True
        except Exception:
            pass
        await asyncio.sleep(0.4 * (attempt + 1))
    return False


def duration(path: str) -> float:
    out = subprocess.run([FFMPEG, "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    if not m:
        raise RuntimeError("Не удалось определить длительность аудио")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def synth(text: str, out_m4a: str) -> float:
    """Генерирует (или берёт из кэша) озвучку и возвращает длительность в секундах."""
    if os.path.exists(out_m4a) and os.path.getsize(out_m4a) > 1000:
        return duration(out_m4a)

    tmp = tempfile.mkdtemp(prefix="tts_edge_")
    try:
        files = []
        for i, part in enumerate(_chunks(text)):
            path = os.path.join(tmp, f"{i:02d}.mp3")
            if not asyncio.run(_save_chunk(part, path)):
                raise RuntimeError(f"Edge TTS не отдал аудио для фрагмента {i}: {part}")
            files.append(path)

        list_path = os.path.join(tmp, "list.txt")
        with open(list_path, "w", encoding="utf-8") as f:
            for path in files:
                f.write(f"file '{path}'\n")

        subprocess.run([
            FFMPEG, "-y", "-f", "concat", "-safe", "0",
            "-i", list_path,
            "-c:a", "aac", "-b:a", "128k", out_m4a,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return duration(out_m4a)
