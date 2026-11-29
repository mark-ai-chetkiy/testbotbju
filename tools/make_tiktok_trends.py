"""Три ролика под российские тикток-форматы: угадайка, бюджет, проверка.

Запуск: python3 tools/make_tiktok_trends.py
Использует ту же модель Piper и стиль, что и make_tiktok_video.py.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

import make_tiktok_video as base
from make_tiktok_video import (
    W, H, FPS, BG, CARD, LINE, TEXT, MUTED, SOFT, GREEN, GREEN_DARK,
    ACCENT_SOFT, FADE, center_text, rounded, pill, phone, progress_bar,
)

ROOT = base.ROOT
FFMPEG = base.FFMPEG
MODEL = base.MODEL
CONFIG = base.CONFIG

F = base.font


def new_bg():
    return Image.new("RGB", (W, H), BG)


def bowl(d, cx, cy, r, soup, topping=None):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#ffffff",
              outline="#cfdbd3", width=4)
    d.ellipse((cx - r + 24, cy - r + 24, cx + r - 24, cy + r - 24), fill=soup)
    if topping:
        for dx, dy in ((-30, -10), (25, 15), (0, 35)):
            d.ellipse((cx + dx - 12, cy + dy - 8, cx + dx + 12, cy + dy + 8),
                      fill=topping)


def mini_product(d, x, y, w, h, label, color):
    rounded(d, (x, y, x + w, y + h), 18, color)
    center_text(d, y + h // 2, label, F(20, True), "#ffffff", x + w // 2)


def big_cta(title, sub):
    def scene(p, t):
        img = base.BG_CTA.copy()
        d = ImageDraw.Draw(img)
        center_text(d, 450, title, F(42, True), "#ffffff")
        center_text(d, 550, sub, F(30), "#d7f6e9")
        rounded(d, (160, 700, 560, 800), 26, "#ffffff")
        center_text(d, 750, "Ссылка в био", F(38, True), GREEN_DARK)
        d.line((360, 830, 360, 910), fill="#ffffff", width=10)
        d.polygon([(320, 890), (400, 890), (360, 940)], fill="#ffffff")
        center_text(d, 1030, "@GymTamagotchi_bot", F(24), "#d7f6e9")
        return img
    return scene


# ---------------- Ролик 2: «Угадай, где больше калорий» ----------------

def u_hook(p, t):
    img = base.BG_HOOK.copy()
    d = ImageDraw.Draw(img)
    center_text(d, 210, "УГАДАЙ", F(66, True), "#8ce9c2")
    center_text(d, 310, "где больше калорий?", F(36, True), "#ffffff")
    bowl(d, 220, 780, 150, "#b53a2e", "#6fa832")
    bowl(d, 500, 780, 150, "#8b6a3f", "#e8c27a")
    center_text(d, 990, "Борщ", F(30, True), "#ffffff", 220)
    center_text(d, 990, "Гречка + курица", F(26, True), "#ffffff", 500)
    pill(d, 232, 1090, "Пиши в комменты", F(24, True), "#ffffff", GREEN_DARK, 24, 13)
    return img


def u_wait(p, t):
    img = new_bg()
    d = phone(img, "УГАДАЙ · ПИШИ В КОММЕНТЫ")
    rounded(d, (130, 370, 590, 500), 22, SOFT)
    center_text(d, 435, "Борщ", F(36, True), GREEN)
    rounded(d, (130, 540, 590, 670), 22, ACCENT_SOFT)
    center_text(d, 605, "Гречка + курица", F(32, True), GREEN_DARK)
    center_text(d, 800, "Ставь вариант в комменты", F(24), MUTED)
    return img


def u_reveal(p, t):
    img = new_bg()
    d = phone(img, "ОТВЕТ")
    rounded(d, (120, 350, 596, 540), 24, CARD, LINE, 2)
    d.text((150, 385), "Борщ", font=F(26, True), fill=TEXT)
    d.text((150, 440), "≈ 200 ккал", font=F(42, True), fill=MUTED)
    rounded(d, (120, 570, 596, 790), 24, SOFT, GREEN, 3)
    d.text((150, 605), "Гречка + курица", font=F(26, True), fill=GREEN_DARK)
    d.text((150, 660), "≈ 570 ккал", font=F(46, True), fill=GREEN)
    center_text(d, 890, "Почти в 3 раза больше", F(26, True), TEXT)
    return img


def u_why(p, t):
    img = new_bg()
    d = phone(img, "ПОЧЕМУ ТАК")
    center_text(d, 400, "Дело не в названии блюда.", F(26, True), TEXT)
    center_text(d, 470, "Вес порции и жир.", F(26, True), GREEN)
    d.line((150, 530, 570, 530), fill=LINE, width=2)
    center_text(d, 600, "150 г курицы + 100 г гречки", F(23), MUTED)
    center_text(d, 660, "≈ 570 ккал", F(34, True), TEXT)
    progress_bar(d, 150, 730, 416, 18, 0.72)
    center_text(d, 830, "Таблицы вручную больше не нужны", F(22), MUTED)
    return img


# ---------------- Ролик 3: «Еда на 300 ₽» ----------------

def r_hook(p, t):
    img = base.BG_HOOK.copy()
    d = ImageDraw.Draw(img)
    center_text(d, 230, "ПИТАНИЕ", F(48, True), "#ffffff")
    center_text(d, 340, "НА 300 ₽", F(72, True), "#8ce9c2")
    center_text(d, 450, "В день. Сытно и по БЖУ.", F(28), "#d6f2e6")
    mini_product(d, 90, 620, 150, 100, "Творог", "#5aa87f")
    mini_product(d, 270, 620, 150, 100, "Яйца", "#d8a93c")
    mini_product(d, 450, 620, 180, 100, "Гречка", "#a77b4f")
    mini_product(d, 90, 760, 150, 100, "Банан", "#e2c14e")
    mini_product(d, 270, 760, 150, 100, "Курица", "#c98b5e")
    mini_product(d, 450, 760, 180, 100, "Овощи", "#6fa832")
    center_text(d, 960, "Всё из обычного магазина", F(24), "#bfe2d1")
    return img


def r_list(p, t):
    img = new_bg()
    d = phone(img, "СПИСОК · ≈ 290 ₽")
    rows = [
        ("Творог 100 г", "45 ₽"),
        ("Яйца 2 шт", "50 ₽"),
        ("Гречка 80 г", "20 ₽"),
        ("Банан", "35 ₽"),
        ("Курица 100 г", "80 ₽"),
        ("Овощи", "60 ₽"),
    ]
    y = 350
    for name, price in rows:
        rounded(d, (125, y, 595, y + 78), 16, CARD, LINE, 1)
        d.text((150, y + 24), name, font=F(24), fill=TEXT)
        d.text((470, y + 24), price, font=F(24, True), fill=GREEN)
        y += 90
    rounded(d, (125, y + 4, 595, y + 82), 16, SOFT)
    d.text((150, y + 28), "ИТОГО", font=F(26, True), fill=GREEN_DARK)
    d.text((470, y + 28), "290 ₽", font=F(26, True), fill=GREEN)
    return img


def r_calc(p, t):
    img = new_bg()
    d = phone(img, "СЧИТАЕМ В МИНИ-ПРИЛОЖЕНИИ")
    rounded(d, (120, 350, 596, 770), 24, CARD, LINE, 2)
    d.text((150, 385), "Итого за день", font=F(26, True), fill=MUTED)
    d.text((150, 435), "≈ 1250 ккал", font=F(46, True), fill=TEXT)
    pill(d, 150, 530, "Б 95 г", F(21, True))
    pill(d, 320, 530, "Ж 38 г", F(21, True))
    pill(d, 150, 594, "У 130 г", F(21, True))
    pill(d, 320, 594, "Норма 1600", F(21, True), GREEN, "#ffffff")
    progress_bar(d, 150, 680, 416, 18, 0.78)
    center_text(d, 850, "Сытно, белок есть, дефицит есть", F(24, True), GREEN)
    return img


def r_verdict(p, t):
    img = new_bg()
    d = phone(img, "РЕЗУЛЬТАТ")
    center_text(d, 430, "Сытно", F(46, True), GREEN)
    center_text(d, 520, "Белок есть", F(40, True), TEXT)
    center_text(d, 610, "В норме", F(40, True), GREEN)
    d.line((160, 690, 560, 690), fill=LINE, width=2)
    center_text(d, 770, "Главное — указать вес порции", F(24), MUTED)
    return img


# ---------------- Ролик 4: «Проверяю перекус» ----------------

def c_hook(p, t):
    img = base.BG_HOOK.copy()
    d = ImageDraw.Draw(img)
    center_text(d, 220, "ПРОВЕРЯЮ", F(66, True), "#8ce9c2")
    center_text(d, 320, "твой перекус", F(40, True), "#ffffff")
    rounded(d, (250, 470, 470, 730), 28, "#f4f1e8")
    d.rectangle((250, 540, 470, 600), fill="#4aa3d8")
    center_text(d, 585, "СЫРОК", F(28, True), "#ffffff", 360)
    center_text(d, 665, "40 г", F(34, True), GREEN_DARK, 360)
    center_text(d, 820, "Кажется безобидным…", F(26), "#d6f2e6")
    return img


def c_product(p, t):
    img = new_bg()
    d = phone(img, "ПРОВЕРКА ПРОДУКТА")
    rounded(d, (120, 360, 596, 620), 24, CARD, LINE, 2)
    d.text((150, 400), "Сырок творожный", font=F(28, True), fill=TEXT)
    d.text((150, 455), "Вес порции: 40 г", font=F(24), fill=MUTED)
    rounded(d, (150, 520, 566, 588), 16, SOFT)
    center_text(d, 554, "Казалось: 60 ккал", F(24, True), GREEN_DARK)
    center_text(d, 730, "Сейчас посчитаем по-настоящему", F(23), MUTED)
    return img


def c_result(p, t):
    img = new_bg()
    d = phone(img, "РЕЗУЛЬТАТ")
    rounded(d, (120, 350, 596, 760), 24, CARD, LINE, 2)
    d.text((150, 390), "Что получилось", font=F(26, True), fill=MUTED)
    d.text((150, 440), "120 ккал", font=F(48, True), fill=TEXT)
    pill(d, 150, 540, "Б 6 г", F(21, True))
    pill(d, 320, 540, "Ж 7 г", F(21, True))
    pill(d, 150, 604, "У 11 г", F(21, True))
    pill(d, 320, 604, "Сахар ~8 г", F(21, True), "#fff0e0", "#a85a1f")
    progress_bar(d, 150, 690, 416, 18, 0.62)
    center_text(d, 860, "Вдвое больше, чем казалось", F(24, True), GREEN)
    return img


def c_compare(p, t):
    img = new_bg()
    d = phone(img, "ВЕС РЕШАЕТ")
    center_text(d, 410, "60 ккал", F(40), MUTED)
    center_text(d, 490, "↓", F(44, True), GREEN)
    center_text(d, 580, "120 ккал", F(52, True), TEXT)
    d.line((150, 660, 570, 660), fill=LINE, width=2)
    center_text(d, 750, "Всегда смотри на граммы", F(26, True), GREEN)
    return img


# ---------------- Сборка ----------------

VIDEOS = [
    {
        "name": "02_ugaday_bju.mp4",
        "key": "ugaday",
        "voice": ("Угадай, где больше калорий: тарелка борща или гречка с курицей? "
                  "Пиши ответ в комменты. Борщ — около двухсот калорий, "
                  "гречка с курицей — почти шестьсот. Дело в весе порции и жире. "
                  "Проверь свои продукты — ссылка в био."),
        "cta": ("Угадал? Проверь", "ссылка в био"),
        "scenes": [
            (0.00, 0.18, u_hook),
            (0.18, 0.34, u_wait),
            (0.34, 0.68, u_reveal),
            (0.68, 0.85, u_why),
        ],
    },
    {
        "name": "03_eda_na_300.mp4",
        "key": "budget",
        "voice": ("Питание на триста рублей в день. Творог, яйца, гречка, банан, "
                  "курица и овощи. Считаю БЖУ прямо в мини-приложении. "
                  "Получается сытно, с белком и в норме. Ссылка в био."),
        "cta": ("Считай свой день", "ссылка в био"),
        "scenes": [
            (0.00, 0.18, r_hook),
            (0.18, 0.46, r_list),
            (0.46, 0.80, r_calc),
            (0.80, 0.88, r_verdict),
        ],
    },
    {
        "name": "04_proveryayu.mp4",
        "key": "proverka",
        "voice": ("Проверяю твой любимый перекус. Творожный сырок кажется безобидным, "
                  "а в нём больше ста калорий. Ввожу вес в приложение — и вижу "
                  "реальные белки, жиры и углеводы. Проверь свой — ссылка в био."),
        "cta": ("Проверь свой перекус", "ссылка в био"),
        "scenes": [
            (0.00, 0.18, c_hook),
            (0.18, 0.38, c_product),
            (0.38, 0.72, c_result),
            (0.72, 0.88, c_compare),
        ],
    },
]


def prepare_audio(text, key):
    wav = f"/tmp/tiktok_{key}.wav"
    m4a = f"/tmp/tiktok_{key}.m4a"
    if not os.path.exists(m4a):
        txt = wav + ".txt"
        with open(txt, "w", encoding="utf-8") as f:
            f.write(text)
        subprocess.run([
            sys.executable, "-m", "piper",
            "-m", MODEL, "-c", CONFIG,
            "-i", txt, "-f", wav,
            "--length_scale", "0.95",
        ], check=True, stdout=subprocess.DEVNULL)
        subprocess.run([FFMPEG, "-y", "-i", wav, "-c:a", "aac", "-b:a", "128k", m4a],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = subprocess.run([FFMPEG, "-i", m4a], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    if not m:
        raise RuntimeError("Не удалось определить длительность аудио")
    return m4a, int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def render_frame(scenes, t, duration):
    for i, (a, b, fn) in enumerate(scenes):
        if t <= b * duration or i == len(scenes) - 1:
            p = max(0, min(1, (t / duration - a) / (b - a)))
            img = fn(p, t)
            if i > 0 and t / duration - a < FADE / duration:
                prev = scenes[i - 1][2](1.0, a * duration)
                img = Image.blend(prev, img, (t / duration - a) * duration / FADE)
            return img
    return scenes[-1][2](1.0, t)


def build(video):
    m4a, duration = prepare_audio(video["voice"], video["key"])
    scenes = video["scenes"] + [(0.88, 1.0, big_cta(*video["cta"]))]
    tmp = tempfile.mkdtemp(prefix=f"tiktok_{video['key']}_")
    try:
        total = int(duration * FPS)
        for n in range(total):
            render_frame(scenes, n / FPS, duration).save(
                os.path.join(tmp, f"f{n:05d}.png"))
        out = os.path.join(ROOT, "tiktok", video["name"])
        subprocess.run([
            FFMPEG, "-y", "-framerate", str(FPS),
            "-i", os.path.join(tmp, "f%05d.png"),
            "-i", m4a,
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            "-movflags", "+faststart", out,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Готово: {video['name']} ({duration:.1f} с)")


def main():
    for video in VIDEOS:
        build(video)


if __name__ == "__main__":
    main()
