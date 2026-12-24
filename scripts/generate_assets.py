#!/usr/bin/env python3
"""Generate cyberpunk hacker terminal assets for Dhanesh45's GitHub Profile README.

Uses real GitHub contribution data from https://github.com/users/Dhanesh45/contributions
(or a cached JSON file via --contributions-file) and real user stats via GitHub API
(or --stats-file). Outputs all assets into assets/.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import pathlib
import random
import re
import urllib.request
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

USERNAME = "Dhanesh45"
BG = (5, 11, 8)            # #050B08
PANEL = (9, 19, 14)        # #09130E
GREEN = (0, 255, 102)      # #00FF66
GREEN_BRIGHT = (204, 255, 224)
GREEN_DIM = (0, 120, 52)
GREEN_DARK = (10, 48, 25)
CELL_COLORS = [
    (13, 27, 19),   # level 0 - empty
    (15, 68, 37),   # level 1
    (8, 128, 60),   # level 2
    (0, 196, 82),   # level 3
    (0, 255, 102),  # level 4 - max #00FF66
]
TEXT_MUTED = (120, 162, 136)
TEXT_LIGHT = (216, 236, 224)
ENEMY_COLORS = [
    (255, 77, 109),   # cyberpunk crimson
    (255, 209, 102),  # amber
    (56, 242, 208),   # cyan-mint
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            r"C:\Windows\Fonts\consolab.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        ]
    )
    for path in candidates:
        p = pathlib.Path(path)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def fetch_contributions() -> Tuple[List[Tuple[str, int]], int]:
    url = f"https://github.com/users/{USERNAME}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Dhanesh45-profile-generator"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")
    days = re.findall(r'<td[^>]*data-date="([^"]+)"[^>]*data-level="(\d)"[^>]*>', raw)
    days_sorted = [(d, int(lvl)) for d, lvl in sorted(days, key=lambda x: x[0])]
    m = re.search(r"(\d[\d,]*)\s+contributions?\s+in\s+the\s+last\s+year", raw)
    total = int(m.group(1).replace(",", "")) if m else sum(lvl for _, lvl in days_sorted)
    return days_sorted, total


def fetch_user_stats() -> dict:
    req_u = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}",
        headers={"User-Agent": "Dhanesh45-profile-generator"},
    )
    with urllib.request.urlopen(req_u, timeout=20) as resp:
        user = json.loads(resp.read().decode("utf-8"))
    req_r = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100",
        headers={"User-Agent": "Dhanesh45-profile-generator"},
    )
    with urllib.request.urlopen(req_r, timeout=20) as resp:
        repos = json.loads(resp.read().decode("utf-8"))
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    return {
        "name": user.get("name") or "Dhanesh Prabhu",
        "login": user.get("login") or USERNAME,
        "public_repos": user.get("public_repos", len(repos)),
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "stars": stars,
    }


def apply_scanlines(draw: ImageDraw.ImageDraw, width: int, height: int, step: int = 3, alpha: int = 42) -> None:
    for y in range(0, height, step):
        draw.line([(0, y), (width, y)], fill=(0, 0, 0, alpha), width=1)


def draw_corner_brackets(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, size: int = 14, color=GREEN, width: int = 2) -> None:
    # Top-left
    draw.line([(x0, y0 + size), (x0, y0), (x0 + size, y0)], fill=color, width=width)
    # Top-right
    draw.line([(x1 - size, y0), (x1, y0), (x1, y0 + size)], fill=color, width=width)
    # Bottom-left
    draw.line([(x0, y1 - size), (x0, y1), (x0 + size, y1)], fill=color, width=width)
    # Bottom-right
    draw.line([(x1 - size, y1), (x1, y1), (x1, y1 - size)], fill=color, width=width)


def build_grid_columns(days: List[Tuple[str, int]], num_cols: int = 53) -> List[List[int]]:
    """Map chronological (date, level) days into a 7-row x num_cols contribution grid."""
    import datetime as dt

    if not days:
        return [[0] * num_cols for _ in range(7)]

    # Build aligned Sunday-start weeks ending on the last date
    end_date = dt.date.fromisoformat(days[-1][0])
    # Convert Python weekday (Mon=0..Sun=6) to Sunday-first index (Sun=0..Sat=6)
    day_map = {dt.date.fromisoformat(d): lvl for d, lvl in days}
    start_date = dt.date.fromisoformat(days[0][0])
    # Align start_date backwards to Sunday
    start_offset = (start_date.weekday() + 1) % 7
    grid_start = start_date - dt.timedelta(days=start_offset)

    cols: List[List[int]] = []
    cur = grid_start
    while cur <= end_date:
        col = []
        for row in range(7):
            d = cur + dt.timedelta(days=row)
            col.append(day_map.get(d, -1) if d > end_date else day_map.get(d, 0))
        cols.append(col)
        cur += dt.timedelta(days=7)

    # Keep the most recent num_cols weeks
    if len(cols) > num_cols:
        cols = cols[-num_cols:]
    while len(cols) < num_cols:
        cols.insert(0, [-1] * 7)

    # Transpose to 7 rows x num_cols
    grid = [[cols[c][r] for c in range(num_cols)] for r in range(7)]
    return grid


# ---------------------------------------------------------------------------
# 1. Animated Matrix Rain Welcome Banner (GIF)
# ---------------------------------------------------------------------------
def generate_matrix_banner(out_path: pathlib.Path, total_contribs: int) -> None:
    W, H = 900, 210
    FRAMES = 44
    DURATION_MS = 85

    rng = random.Random(45)
    col_w = 18
    row_h = 15
    num_cols = W // col_w
    num_rows = H // row_h + 2
    glyphs = list("0123456789ABCDEF<>/{}[]#$%*+=:~")

    font_rain = load_font(13, bold=True)
    font_title = load_font(50, bold=True)
    font_sub = load_font(14, bold=True)
    font_meta = load_font(11, bold=False)

    # Configure seamless looping streams (period divides FRAMES)
    streams = []
    for c in range(num_cols):
        speed = rng.choice([1, 1, 2])
        tail = rng.randint(6, 13)
        start_row = rng.randint(0, num_rows + tail)
        col_chars = [rng.choice(glyphs) for _ in range(FRAMES + num_rows)]
        streams.append({
            "x": c * col_w + 3,
            "start": start_row,
            "speed": speed,
            "tail": tail,
            "chars": col_chars,
            "phase": rng.randint(0, 100),
            "bright_boost": rng.uniform(0.75, 1.0),
        })

    # Pre-render static glowing title overlay onto RGBA layer
    title_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(title_layer)

    # Dark vignette pill behind title for high readability
    pill = (170, 38, 730, 172)
    td.rounded_rectangle(pill, radius=10, fill=(5, 11, 8, 212), outline=(0, 255, 102, 165), width=2)
    td.rounded_rectangle((176, 44, 724, 166), radius=7, fill=None, outline=(0, 255, 102, 48), width=1)

    title_text = "DHANESH.EXE"
    tb = td.textbbox((0, 0), title_text, font=font_title)
    tw = tb[2] - tb[0]
    tx = (W - tw) // 2
    ty = 56

    # Glow pass
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.text((tx, ty), title_text, font=font_title, fill=(0, 255, 102, 220))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=7))
    title_layer = Image.alpha_composite(title_layer, glow_layer)

    # Crisp foreground text
    td = ImageDraw.Draw(title_layer)
    td.text((tx, ty), title_text, font=font_title, fill=(214, 255, 228, 255))
    td.text((tx, ty), title_text, font=font_title, fill=(0, 255, 102, 255), stroke_width=0)

    sub_text = "// FULL STACK DEVELOPER  ·  @DHANESH45 //"
    sb = td.textbbox((0, 0), sub_text, font=font_sub)
    td.text(((W - (sb[2] - sb[0])) // 2, 122), sub_text, font=font_sub, fill=(0, 255, 102, 255))

    meta_text = f"SYSTEM: READY   |   NODE: GITHUB.COM/DHANESH45   |   CONTRIBS: {total_contribs}/YR"
    mb = td.textbbox((0, 0), meta_text, font=font_meta)
    td.text(((W - (mb[2] - mb[0])) // 2, 146), meta_text, font=font_meta, fill=(138, 198, 160, 255))

    # Corner accents on frame
    draw_corner_brackets(td, 8, 8, W - 9, H - 9, size=16, color=(0, 255, 102, 240), width=2)
    td.rectangle((1, 1, W - 2, H - 2), outline=(0, 255, 102, 95), width=2)

    frames = []
    # Precompute subtle scanline overlay
    scan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    apply_scanlines(ImageDraw.Draw(scan), W, H, step=3, alpha=34)

    for f in range(FRAMES):
        img = Image.new("RGBA", (W, H), (*BG, 255))
        draw = ImageDraw.Draw(img)

        # Very subtle horizontal guide ticks (no harsh vertical stripes)
        for gy in range(42, H, 42):
            draw.line([(0, gy), (W, gy)], fill=(0, 80, 32, 24), width=1)

        # Matrix rain streams (exact loop cycle)
        cycle = FRAMES
        for s in streams:
            travel = num_rows + s["tail"] + 2
            progress = ((f / cycle) * s["speed"] + s["start"] / travel) % 1.0
            head_y = int(progress * travel) - 1
            for t in range(s["tail"]):
                ry = head_y - t
                if 0 <= ry < num_rows:
                    py = ry * row_h - 6
                    if t == 0:
                        color = (220, 255, 232, int(245 * s["bright_boost"]))
                    elif t == 1:
                        color = (0, 255, 102, int(235 * s["bright_boost"]))
                    else:
                        fade = max(0.08, 1.0 - (t / s["tail"]))
                        g_val = int(235 * fade * s["bright_boost"])
                        a_val = int(215 * fade)
                        color = (0, g_val, int(g_val * 0.42), a_val)
                    ch = s["chars"][(ry + (f // 3) + s["phase"]) % len(s["chars"])]
                    draw.text((s["x"], py), ch, font=font_rain, fill=color)

        # Composite title box + sleek blinking cursor next to title
        img = Image.alpha_composite(img, title_layer)
        d2 = ImageDraw.Draw(img)
        if (f // 6) % 2 == 0:
            cursor_x = tx + tw + 10
            d2.rectangle((cursor_x, ty + 10, cursor_x + 10, ty + 46), fill=(0, 255, 102, 245))

        # Clean corner header tags (well inside corner brackets)
        d2.text((30, 14), ">_ INIT: CYBER_PROFILE", font=font_meta, fill=(0, 255, 102, 210))
        right_tag = "NODE // 0x45"
        rb = d2.textbbox((0, 0), right_tag, font=font_meta)
        d2.text((W - (rb[2] - rb[0]) - 30, 14), right_tag, font=font_meta, fill=(0, 255, 102, 165))

        # Scanlines
        img = Image.alpha_composite(img, scan)
        rgb = img.convert("RGB").quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        frames.append(rgb)

    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Generated {out_path} ({out_path.stat().st_size / 1024:.1f} KB, {FRAMES} frames)")


# ---------------------------------------------------------------------------
# 2. Animated Contribution Space Shooter (GIF)
# ---------------------------------------------------------------------------
ALIEN_SPRITE_A = [
    "00100000100",
    "00010001000",
    "00111111100",
    "01101110110",
    "11111111111",
    "10111111101",
    "10100000101",
    "00011011000",
]
ALIEN_SPRITE_B = [
    "00100000100",
    "10010001001",
    "10111111101",
    "11101110111",
    "11111111111",
    "01111111110",
    "00100000100",
    "01000000010",
]
SHIP_SPRITE = [
    "00000100000",
    "00001110000",
    "00001110000",
    "01011111010",
    "01111011110",
    "11111011111",
    "11101110111",
    "10000100001",
]


def draw_pixel_sprite(draw: ImageDraw.ImageDraw, sprite: List[str], cx: float, cy: float, scale: int, color, core_color=None) -> None:
    sh = len(sprite)
    sw = len(sprite[0])
    ox = int(cx - (sw * scale) / 2)
    oy = int(cy - (sh * scale) / 2)
    for r, row in enumerate(sprite):
        for c, ch in enumerate(row):
            if ch == "1":
                px = ox + c * scale
                py = oy + r * scale
                fill = core_color if (core_color and r in (2, 3) and c in (4, 5, 6)) else color
                draw.rectangle((px, py, px + scale - 1, py + scale - 1), fill=fill)


def generate_space_shooter(out_path: pathlib.Path, days: List[Tuple[str, int]], total_contribs: int) -> None:
    W, H = 900, 268
    FRAMES = 96
    DURATION_MS = 65

    rng = random.Random(2026)
    font_hud = load_font(12, bold=True)
    font_small = load_font(10, bold=True)
    font_tiny = load_font(9, bold=False)

    grid = build_grid_columns(days, num_cols=53)

    # Grid geometry in the upper-middle area
    cell = 11
    gap = 3
    grid_w = 53 * (cell + gap) - gap
    grid_x0 = (W - grid_w) // 2 + 12
    grid_y0 = 42
    grid_bottom = grid_y0 + 7 * (cell + gap) - gap  # 42 + 95 = 137

    # Combat arena sits cleanly BELOW the real contribution grid
    # Enemies patrol & descend in the tactical combat strip, lasers shoot across it!
    arena_y_top = grid_bottom + 18
    ship_y = H - 54

    # Background stars
    stars = [
        (rng.randint(12, W - 12), rng.randint(34, H - 30), rng.choice([1, 1, 2]), rng.randint(0, FRAMES))
        for _ in range(52)
    ]

    # Enemies: 8 cyberpunk invaders spaced neatly across the arena
    def make_enemies():
        es = []
        xs = [110, 210, 310, 410, 510, 610, 710, 800]
        for idx, bx in enumerate(xs):
            es.append({
                "id": idx,
                "base_x": bx,
                "x": float(bx),
                "y": float(arena_y_top + 14 + (idx % 2) * 14),
                "base_y": float(arena_y_top + 14 + (idx % 2) * 14),
                "color": ENEMY_COLORS[idx % len(ENEMY_COLORS)],
                "alive": True,
                "respawn_at": -1,
                "hit_flash": 0,
            })
        return es

    enemies = make_enemies()
    lasers = []
    explosions = []
    popups = []
    score = 0
    hits = 0

    ship_x = float(W // 2)
    muzzle_flash = 0
    shake_frames = 0

    # Pre-plan target cycle order so the GIF shows crisp action every few frames
    target_order = [2, 5, 1, 6, 3, 0, 7, 4, 2, 6, 1, 4, 7, 3, 5, 0]
    target_ptr = 0
    cooldown = 2

    scan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    apply_scanlines(ImageDraw.Draw(scan), W, H, step=3, alpha=40)

    # Pre-render static chrome + real contribution grid
    base_bg = Image.new("RGBA", (W, H), (*BG, 255))
    bd = ImageDraw.Draw(base_bg)
    bd.rounded_rectangle((1, 1, W - 2, H - 2), radius=10, fill=(*BG, 255), outline=(0, 255, 102, 140), width=2)
    # Top HUD bar
    bd.rounded_rectangle((2, 2, W - 3, 30), radius=9, fill=(10, 24, 16, 255))
    bd.line([(2, 30), (W - 3, 30)], fill=(0, 255, 102, 95), width=1)
    bd.ellipse((14, 12, 22, 20), fill=(255, 95, 86, 255))
    bd.ellipse((28, 12, 36, 20), fill=(255, 189, 46, 255))
    bd.ellipse((42, 12, 50, 20), fill=(0, 255, 102, 255))
    bd.text((64, 9), "SPACE_SHOOTER // @DHANESH45", font=font_hud, fill=(0, 255, 102, 255))

    # Real contribution grid panel FIRST, then day labels + cells ON TOP
    bd.rounded_rectangle((grid_x0 - 40, grid_y0 - 6, grid_x0 + grid_w + 10, grid_bottom + 6), radius=6, fill=(4, 12, 8, 225), outline=(0, 255, 102, 68), width=1)

    # Day labels (visible ON TOP of panel!)
    bd.text((grid_x0 - 30, grid_y0 + 14), "MON", font=font_tiny, fill=(138, 190, 158, 255))
    bd.text((grid_x0 - 30, grid_y0 + 42), "WED", font=font_tiny, fill=(138, 190, 158, 255))
    bd.text((grid_x0 - 30, grid_y0 + 70), "FRI", font=font_tiny, fill=(138, 190, 158, 255))

    for r in range(7):
        for c in range(53):
            lvl = grid[r][c]
            if lvl < 0:
                continue
            cx = grid_x0 + c * (cell + gap)
            cy = grid_y0 + r * (cell + gap)
            color = (*CELL_COLORS[lvl], 255)
            bd.rounded_rectangle((cx, cy, cx + cell - 1, cy + cell - 1), radius=2, fill=color)
            if lvl == 4:
                bd.rounded_rectangle((cx, cy, cx + cell - 1, cy + cell - 1), radius=2, outline=(190, 255, 215, 140), width=1)

    # Bottom footer bar
    bd.line([(2, H - 24), (W - 3, H - 24)], fill=(0, 255, 102, 70), width=1)
    bd.rectangle((2, H - 23, W - 3, H - 3), fill=(9, 20, 14, 255))
    bd.text((16, H - 18), f"REAL GITHUB GRID · {total_contribs} CONTRIBUTIONS (LAST YEAR)", font=font_tiny, fill=(140, 202, 162, 255))
    # Legend
    lx = W - 155
    bd.text((lx - 30, H - 18), "LESS", font=font_tiny, fill=(110, 152, 126, 255))
    for i, lc in enumerate(CELL_COLORS):
        bd.rectangle((lx + i * 11, H - 17, lx + i * 11 + 8, H - 9), fill=(*lc, 255))
    bd.text((lx + 58, H - 18), "MORE", font=font_tiny, fill=(110, 152, 126, 255))

    center_note = "ANIMATED VISUAL · NOT PLAYABLE"
    cb = bd.textbbox((0, 0), center_note, font=font_tiny)
    bd.text(((W - (cb[2] - cb[0])) // 2 + 12, H - 18), center_note, font=font_tiny, fill=(0, 255, 102, 160))

    # Active cells for subtle celebratory glint when enemy explodes
    active_cells = [(r, c) for r in range(7) for c in range(53) if grid[r][c] >= 2]

    frames = []
    for f in range(FRAMES):
        # Update enemies patrol movement
        wave_dx = math.sin(f / FRAMES * math.pi * 4) * 28.0
        for e in enemies:
            if not e["alive"] and f >= e["respawn_at"]:
                e["alive"] = True
                e["hit_flash"] = 4
            if e["alive"]:
                e["x"] = e["base_x"] + wave_dx
                e["y"] = e["base_y"] + math.sin((f * 0.22) + e["id"] * 0.9) * 5.0
                if e["hit_flash"] > 0:
                    e["hit_flash"] -= 1

        # Move ship smoothly toward current target
        tid = target_order[target_ptr % len(target_order)]
        tgt = enemies[tid]
        desired_x = tgt["x"]
        dx = desired_x - ship_x
        ship_x += max(-24.0, min(24.0, dx * 0.42))

        # Fire laser bolts frequently
        cooldown -= 1
        if cooldown <= 0 and abs(ship_x - desired_x) < 28 and tgt["alive"]:
            lasers.append({"x": ship_x - 7, "y": ship_y - 12, "vy": -11.5})
            lasers.append({"x": ship_x + 7, "y": ship_y - 12, "vy": -11.5})
            muzzle_flash = 3
            target_ptr += 1
            cooldown = 5
        elif cooldown <= 0:
            # Stray suppression bolt even while gliding for continuous visual action
            lasers.append({"x": ship_x, "y": ship_y - 13, "vy": -12.0})
            muzzle_flash = 2
            cooldown = 7

        if muzzle_flash > 0:
            muzzle_flash -= 1

        # Update lasers & detect collisions with enemies
        new_lasers = []
        for b in lasers:
            b["y"] += b["vy"]
            hit_enemy = None
            for e in enemies:
                if e["alive"] and abs(b["x"] - e["x"]) < 20 and abs(b["y"] - e["y"]) < 14:
                    hit_enemy = e
                    break
            if hit_enemy is not None:
                hit_enemy["alive"] = False
                hit_enemy["respawn_at"] = f + 24
                hits += 1
                score += 100
                shake_frames = 2
                particles = []
                for pi in range(16):
                    ang = (pi / 16) * math.pi * 2 + rng.uniform(-0.2, 0.2)
                    spd = rng.uniform(2.2, 6.2)
                    particles.append({
                        "x": hit_enemy["x"],
                        "y": hit_enemy["y"],
                        "vx": math.cos(ang) * spd,
                        "vy": math.sin(ang) * spd,
                        "size": rng.choice([2, 3, 4]),
                        "color": rng.choice([(255, 255, 255), GREEN, hit_enemy["color"], (255, 230, 120)]),
                    })
                explosions.append({"x": hit_enemy["x"], "y": hit_enemy["y"], "age": 0, "max_age": 12, "color": hit_enemy["color"], "particles": particles})
                popups.append({"x": hit_enemy["x"], "y": hit_enemy["y"] - 6, "age": 0, "max_age": 14, "text": "+100"})
            elif b["y"] > grid_bottom + 14:
                new_lasers.append(b)
        lasers = new_lasers

        # Update explosions
        new_exp = []
        for ex in explosions:
            ex["age"] += 1
            for p in ex["particles"]:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vx"] *= 0.90
                p["vy"] *= 0.90
            if ex["age"] < ex["max_age"]:
                new_exp.append(ex)
        explosions = new_exp

        # Update score popups
        popups = [pp for pp in popups if pp["age"] < pp["max_age"]]
        for pp in popups:
            pp["age"] += 1
            pp["y"] -= 1.3

        # Compose frame
        img = base_bg.copy()
        draw = ImageDraw.Draw(img)

        # Twinkling stars in combat arena
        for sx, sy, ss, sp in stars:
            if sy < grid_bottom + 4:
                continue
            tw = 0.5 + 0.5 * math.sin((f + sp) * 0.35)
            alpha = int(50 + 130 * tw)
            draw.rectangle((sx, sy, sx + ss - 1, sy + ss - 1), fill=(180, 255, 210, alpha))

        # Subtle pulsing highlight on a few real active contribution cells (shows living link!)
        if active_cells:
            for k in range(3):
                r, c = active_cells[(f * 2 + k * 7) % len(active_cells)]
                cx = grid_x0 + c * (cell + gap)
                cy = grid_y0 + r * (cell + gap)
                draw.rounded_rectangle((cx - 1, cy - 1, cx + cell, cy + cell), radius=2, outline=(210, 255, 225, 190), width=1)

        # Subtle arena divider line
        for lx in range(20, W - 20, 14):
            draw.line([(lx, grid_bottom + 10), (lx + 6, grid_bottom + 10)], fill=(0, 255, 102, 42), width=1)

        # Draw enemies (animated 2-frame pixel sprites)
        sprite = ALIEN_SPRITE_A if (f // 6) % 2 == 0 else ALIEN_SPRITE_B
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)

        for e in enemies:
            if not e["alive"]:
                continue
            col = (255, 255, 255, 255) if e["hit_flash"] > 0 else (*e["color"], 255)
            gd.ellipse((e["x"] - 18, e["y"] - 12, e["x"] + 18, e["y"] + 12), fill=(*e["color"], 65))
            draw_pixel_sprite(draw, sprite, e["x"], e["y"], scale=2, color=col, core_color=(255, 255, 255, 255))

        # Draw laser projectiles with bright neon trails
        for b in lasers:
            bx, by = b["x"], b["y"]
            gd.rectangle((bx - 4, by - 4, bx + 4, by + 18), fill=(0, 255, 102, 130))
            draw.rectangle((bx - 2, by, bx + 2, by + 16), fill=(0, 255, 102, 230))
            draw.rectangle((bx - 1, by - 1, bx + 1, by + 11), fill=(225, 255, 238, 255))

        # Draw explosions (shockwave ring + core flash + flying particles)
        for ex in explosions:
            t = ex["age"] / ex["max_age"]
            rad = 6 + t * 28
            ring_alpha = int(255 * (1 - t))
            draw.ellipse(
                (ex["x"] - rad, ex["y"] - rad, ex["x"] + rad, ex["y"] + rad),
                outline=(*ex["color"], ring_alpha),
                width=2,
            )
            if ex["age"] <= 3:
                cr = 14 - ex["age"] * 3
                gd.ellipse((ex["x"] - cr - 6, ex["y"] - cr - 6, ex["x"] + cr + 6, ex["y"] + cr + 6), fill=(255, 255, 220, 180))
                draw.ellipse((ex["x"] - cr, ex["y"] - cr, ex["x"] + cr, ex["y"] + cr), fill=(255, 255, 240, 255))
            for p in ex["particles"]:
                pa = int(255 * max(0.0, 1 - t))
                ps = p["size"]
                draw.rectangle((p["x"], p["y"], p["x"] + ps, p["y"] + ps), fill=(*p["color"], pa))

        # Draw player delta spaceship + thruster exhaust + muzzle flash
        gd.ellipse((ship_x - 24, ship_y - 12, ship_x + 24, ship_y + 18), fill=(0, 255, 102, 85))
        flame_len = 8 + (f % 3) * 4
        draw.polygon([(ship_x - 5, ship_y + 9), (ship_x + 5, ship_y + 9), (ship_x, ship_y + 9 + flame_len)], fill=(0, 255, 102, 235))
        draw.polygon([(ship_x - 3, ship_y + 9), (ship_x + 3, ship_y + 9), (ship_x, ship_y + 6 + flame_len // 2)], fill=(230, 255, 240, 255))
        draw_pixel_sprite(draw, SHIP_SPRITE, ship_x, ship_y, scale=3, color=(0, 255, 102, 255), core_color=(220, 255, 235, 255))
        if muzzle_flash > 0:
            draw.ellipse((ship_x - 9, ship_y - 18, ship_x - 5, ship_y - 11), fill=(240, 255, 245, 255))
            draw.ellipse((ship_x + 5, ship_y - 18, ship_x + 9, ship_y - 11), fill=(240, 255, 245, 255))

        glow = glow.filter(ImageFilter.GaussianBlur(radius=5))
        img = Image.alpha_composite(img, glow)
        d2 = ImageDraw.Draw(img)

        # Popups
        for pp in popups:
            pa = int(255 * (1 - pp["age"] / pp["max_age"]))
            d2.text((pp["x"] - 12, pp["y"]), pp["text"], font=font_small, fill=(230, 255, 238, pa))

        # Dynamic HUD stats
        hud_right = f"HITS {hits:02d}  |  SCORE {score:04d}  |  {total_contribs} CONTRIBS"
        hb = d2.textbbox((0, 0), hud_right, font=font_hud)
        d2.text((W - (hb[2] - hb[0]) - 16, 9), hud_right, font=font_hud, fill=(210, 255, 224, 255))

        # Subtle impact shake on explosion frame
        if shake_frames > 0:
            shake_frames -= 1
            ox = rng.choice([-2, 2])
            oy = rng.choice([-1, 1])
            shifted = Image.new("RGBA", (W, H), (*BG, 255))
            shifted.paste(img, (ox, oy))
            img = shifted

        img = Image.alpha_composite(img, scan)
        rgb = img.convert("RGB").quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        frames.append(rgb)

    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Generated {out_path} ({out_path.stat().st_size / 1024:.1f} KB, {FRAMES} frames, hits={hits})")


# ---------------------------------------------------------------------------
# 3. Static Terminal Introduction SVG (NO avatar inside!)
# ---------------------------------------------------------------------------
def generate_terminal_svg(out_path: pathlib.Path, stats: dict) -> None:
    name = html.escape(stats["name"])
    login = html.escape(stats["login"])
    repos = stats["public_repos"]
    stars = stats["stars"]
    followers = stats["followers"]
    following = stats["following"]

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="292" viewBox="0 0 640 292" role="img" aria-label="dhanesh45@github terminal introduction">
  <defs>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000000" fill-opacity="0.24"/>
    </pattern>
    <linearGradient id="headerBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#112219"/>
      <stop offset="100%" stop-color="#0A1610"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'IBM Plex Mono', 'JetBrains Mono', 'Fira Code', 'Cascadia Mono', Consolas, monospace; }}
      .blink {{ animation: blink 1.1s steps(1, end) infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>

  <!-- Outer frame -->
  <rect x="1" y="1" width="638" height="290" rx="10" fill="#050B08" stroke="#00FF66" stroke-opacity="0.72" stroke-width="1.5"/>

  <!-- Subtle inner glow border -->
  <rect x="5" y="5" width="630" height="282" rx="7" fill="none" stroke="#00FF66" stroke-opacity="0.14" stroke-width="1"/>

  <!-- Title bar -->
  <path d="M2 11 a9 9 0 0 1 9 -9 h618 a9 9 0 0 1 9 9 v25 h-636 z" fill="url(#headerBg)"/>
  <line x1="2" y1="36" x2="638" y2="36" stroke="#00FF66" stroke-opacity="0.35" stroke-width="1"/>
  <circle cx="20" cy="19" r="5" fill="#FF5F56"/>
  <circle cx="36" cy="19" r="5" fill="#FFBD2E"/>
  <circle cx="52" cy="19" r="5" fill="#00FF66"/>
  <text x="320" y="23" text-anchor="middle" class="mono" font-size="11.5" fill="#A9CDB7" font-weight="600">dhanesh45@github: ~/profile — zsh</text>
  <text x="618" y="23" text-anchor="end" class="mono" font-size="10" fill="#5D876E">tmux 3.4</text>

  <!-- Command line -->
  <text x="24" y="66" class="mono" font-size="13.5"><tspan font-weight="700" fill="#00FF66">dhanesh45@github</tspan><tspan fill="#7CA88E">:~$ </tspan><tspan font-weight="600" fill="#E6FFF0">whoami</tspan></text>

  <!-- Output separator -->
  <line x1="24" y1="78" x2="616" y2="78" stroke="#00FF66" stroke-opacity="0.22" stroke-dasharray="4 4"/>

  <!-- Profile fields -->
  <g class="mono" font-size="13">
    <text x="24" y="106" fill="#00FF66" font-weight="700">Name</text>
    <text x="118" y="106" fill="#5E876E">:</text>
    <text x="134" y="106" fill="#E6FFF0" font-weight="600">{name}</text>

    <text x="24" y="130" fill="#00FF66" font-weight="700">Username</text>
    <text x="118" y="130" fill="#5E876E">:</text>
    <text x="134" y="130" fill="#C9EED8">{login}</text>

    <text x="24" y="154" fill="#00FF66" font-weight="700">Role</text>
    <text x="118" y="154" fill="#5E876E">:</text>
    <text x="134" y="154" fill="#C9EED8">Aspiring Full Stack Developer</text>

    <text x="24" y="178" fill="#00FF66" font-weight="700">Stack</text>
    <text x="118" y="178" fill="#5E876E">:</text>
    <text x="134" y="178" fill="#C9EED8">JavaScript, React, Java, CSS</text>

    <text x="24" y="202" fill="#00FF66" font-weight="700">GitHub</text>
    <text x="118" y="202" fill="#5E876E">:</text>
    <text x="134" y="202" fill="#4DFF91" text-decoration="underline">https://github.com/Dhanesh45</text>

    <text x="24" y="226" fill="#00FF66" font-weight="700">Metrics</text>
    <text x="118" y="226" fill="#5E876E">:</text>
    <text x="134" y="226" fill="#A9CDB7">{repos} public repos  ·  {stars} stars  ·  {followers} followers  ·  {following} following</text>
  </g>

  <!-- ANSI Palette Swatches -->
  <g transform="translate(432, 95)">
    <text x="0" y="0" class="mono" font-size="9" fill="#5E876E">// TERMINAL PALETTE</text>
    <rect x="0" y="10" width="20" height="12" rx="2" fill="#0A1A12" stroke="#00FF66" stroke-opacity="0.35"/>
    <rect x="24" y="10" width="20" height="12" rx="2" fill="#0F4425"/>
    <rect x="48" y="10" width="20" height="12" rx="2" fill="#08803C"/>
    <rect x="72" y="10" width="20" height="12" rx="2" fill="#00C452"/>
    <rect x="96" y="10" width="20" height="12" rx="2" fill="#00FF66"/>
    <rect x="120" y="10" width="20" height="12" rx="2" fill="#5CFFA1"/>
    <rect x="144" y="10" width="20" height="12" rx="2" fill="#B5FFD4"/>
  </g>

  <!-- Idle prompt with blinking cursor -->
  <text x="24" y="254" class="mono" font-size="12.5"><tspan font-weight="700" fill="#00FF66">dhanesh45@github</tspan><tspan fill="#7CA88E">:~$ </tspan><tspan fill="#00FF66" class="blink">█</tspan></text>

  <!-- Bottom tmux status bar -->
  <path d="M2 266 h636 v15 a9 9 0 0 1 -9 9 h-618 a9 9 0 0 1 -9 -9 z" fill="#0D2216"/>
  <line x1="2" y1="266" x2="638" y2="266" stroke="#00FF66" stroke-opacity="0.28" stroke-width="1"/>
  <rect x="12" y="270" width="52" height="16" rx="2" fill="#00FF66"/>
  <text x="38" y="281.5" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="#050B08">PROFILE</text>
  <text x="76" y="281.5" class="mono" font-size="9.5" fill="#9BC3AB">0:whoami*  1:repos  2:stack  3:stats</text>
  <text x="624" y="281.5" text-anchor="end" class="mono" font-size="9.5" fill="#6D9B80">UTF-8  |  GITHUB README</text>

  <!-- Subtle CRT scanlines -->
  <rect x="1" y="1" width="638" height="290" rx="10" fill="url(#scanlines)" pointer-events="none"/>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


# ---------------------------------------------------------------------------
# 4. Initial Real-Data Contribution Snake SVG (SMIL animated, zero JS)
#    (GitHub Actions overwrites this with Platane/snk on schedule.)
# ---------------------------------------------------------------------------
def generate_contribution_snake_svg(out_path: pathlib.Path, days: List[Tuple[str, int]], total_contribs: int) -> None:
    grid = build_grid_columns(days, num_cols=53)
    cell = 12
    gap = 3
    pad_x = 24
    pad_y = 34
    W = pad_x * 2 + 53 * (cell + gap) - gap
    H = pad_y + 7 * (cell + gap) - gap + 28

    hex_colors = ["#0D1B13", "#0F4425", "#08803C", "#00C452", "#00FF66"]

    # Build serpentine snake path across the real grid
    path_coords = []
    for c in range(53):
        rows = range(7) if c % 2 == 0 else range(6, -1, -1)
        for r in rows:
            px = pad_x + c * (cell + gap) + cell / 2
            py = pad_y + r * (cell + gap) + cell / 2
            path_coords.append((px, py))

    def build_values_str(offset: int) -> str:
        pts = []
        n = len(path_coords)
        # Sample every 3rd cell + loop back to start for compact smooth SVG
        indices = list(range(0, n, 2)) + [n - 1, 0]
        for i in indices:
            x, y = path_coords[(i - offset) % n]
            pts.append(f"{x:.1f},{y:.1f}")
        return ";".join(pts)

    cells_svg = []
    for r in range(7):
        for c in range(53):
            lvl = grid[r][c]
            if lvl < 0:
                continue
            cx = pad_x + c * (cell + gap)
            cy = pad_y + r * (cell + gap)
            stroke = ' stroke="#B8FFD5" stroke-opacity="0.55" stroke-width="0.6"' if lvl == 4 else ""
            cells_svg.append(f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2" fill="{hex_colors[lvl]}"{stroke}/>')

    dur = 26
    snake_segments = []
    seg_specs = [
        (0, 5.8, "#E6FFF0", 1.0),
        (1, 5.4, "#00FF66", 0.95),
        (2, 5.0, "#00FF66", 0.85),
        (3, 4.6, "#00D657", 0.72),
        (4, 4.2, "#00A645", 0.58),
        (5, 3.8, "#007A33", 0.44),
        (6, 3.4, "#0F4425", 0.30),
    ]
    for offset, radius, color, opacity in seg_specs:
        # Build motion path shifted cleanly by begin offset using SVG animateMotion
        path_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in path_coords) + " Z"
        begin = f"-{offset * 0.085:.2f}s"
        snake_segments.append(
            f'<circle r="{radius}" fill="{color}" fill-opacity="{opacity}">'
            f'<animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite" path="{path_d}"/>'
            f"</circle>"
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Dhanesh45 GitHub contribution snake">
  <defs>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <style>
      .mono {{ font-family: 'IBM Plex Mono', 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
    </style>
  </defs>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="#050B08" stroke="#00FF66" stroke-opacity="0.55" stroke-width="1.5"/>
  <text x="{pad_x}" y="22" class="mono" font-size="11" font-weight="700" fill="#00FF66">CONTRIBUTION_SNAKE // @DHANESH45</text>
  <text x="{W - pad_x}" y="22" text-anchor="end" class="mono" font-size="10.5" fill="#9BC3AB">{total_contribs} contributions in the last year (verified)</text>
  <g>{''.join(cells_svg)}</g>
  <g filter="url(#glow)">{''.join(snake_segments)}</g>
  <text x="{pad_x}" y="{H - 10}" class="mono" font-size="9.5" fill="#6D9B80">Real GitHub contribution grid · Auto-refreshed via GitHub Actions</text>
  <text x="{W - pad_x}" y="{H - 10}" text-anchor="end" class="mono" font-size="9.5" fill="#6D9B80">LESS  ■ ■ ■ ■ ■  MORE</text>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


# ---------------------------------------------------------------------------
# 5. Cyberpunk Section Divider SVG
# ---------------------------------------------------------------------------
def generate_divider_svg(out_path: pathlib.Path) -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="18" viewBox="0 0 900 18" role="presentation">
  <defs>
    <linearGradient id="neonLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00FF66" stop-opacity="0"/>
      <stop offset="18%" stop-color="#00FF66" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#00FF66" stop-opacity="1"/>
      <stop offset="82%" stop-color="#00FF66" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#00FF66" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="0" y1="9" x2="900" y2="9" stroke="url(#neonLine)" stroke-width="1.5"/>
  <polygon points="450,3 456,9 450,15 444,9" fill="#050B08" stroke="#00FF66" stroke-width="1.5"/>
  <circle cx="450" cy="9" r="2" fill="#00FF66"/>
  <circle cx="380" cy="9" r="2" fill="#00FF66" fill-opacity="0.65"/>
  <circle cx="520" cy="9" r="2" fill="#00FF66" fill-opacity="0.65"/>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


# ---------------------------------------------------------------------------
# 6. Cyberpunk Anime Section Banner SVG
# ---------------------------------------------------------------------------
def generate_anime_svg(out_path: pathlib.Path) -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="136" viewBox="0 0 900 136" role="img" aria-label="Cyberpunk Anime terminal panel">
  <defs>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000000" fill-opacity="0.28"/>
    </pattern>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050B08"/>
      <stop offset="60%" stop-color="#091A11"/>
      <stop offset="100%" stop-color="#050B08"/>
    </linearGradient>
    <style>
      .mono { font-family: 'IBM Plex Mono', 'JetBrains Mono', 'Fira Code', Consolas, monospace; }
      .pulse { animation: pulse 2.6s ease-in-out infinite; }
      @keyframes pulse { 0%, 100% { opacity: 0.55; } 50% { opacity: 1; } }
    </style>
  </defs>

  <rect x="1" y="1" width="898" height="134" rx="10" fill="url(#bgGrad)" stroke="#00FF66" stroke-opacity="0.6" stroke-width="1.5"/>

  <!-- Geometric neon mecha crest on left -->
  <g transform="translate(86, 68)">
    <polygon points="0,-46 40,-23 40,23 0,46 -40,23 -40,-23" fill="#041009" stroke="#00FF66" stroke-width="1.8" class="pulse"/>
    <polygon points="0,-32 28,-16 28,16 0,32 -28,16 -28,-16" fill="none" stroke="#00FF66" stroke-opacity="0.4" stroke-width="1"/>
    <line x1="-22" y1="-6" x2="-4" y2="2" stroke="#00FF66" stroke-width="2.5"/>
    <line x1="22" y1="-6" x2="4" y2="2" stroke="#00FF66" stroke-width="2.5"/>
    <circle cx="-12" cy="-2" r="2.2" fill="#E6FFF0"/>
    <circle cx="12" cy="-2" r="2.2" fill="#E6FFF0"/>
    <polyline points="-12,16 0,24 12,16" fill="none" stroke="#00FF66" stroke-width="1.5"/>
  </g>

  <!-- Right terminal panel copy -->
  <text x="158" y="42" class="mono" font-size="11" fill="#00FF66" font-weight="700">// ~/INTERESTS/ANIME.LOG</text>
  <text x="158" y="72" class="mono" font-size="22" fill="#E6FFF0" font-weight="700">CODE BY DAY  ·  ANIME BY NIGHT</text>
  <text x="158" y="96" class="mono" font-size="12" fill="#A9CDB7">Fueled by cyberpunk worlds, sharp storylines, DSA grinds, and late-night builds.</text>
  <text x="158" y="116" class="mono" font-size="10.5" fill="#5D876E">&gt; tags: [anime]  [cyberpunk]  [development]  [dsa]  [ai]</text>

  <!-- Subtle vertical katakana motif on far right -->
  <g class="mono" font-size="13" fill="#00FF66" fill-opacity="0.38" text-anchor="middle">
    <text x="854" y="34">ア</text>
    <text x="854" y="54">ニ</text>
    <text x="854" y="74">メ</text>
    <text x="854" y="94">部</text>
    <text x="854" y="114">録</text>
  </g>
  <line x1="826" y1="20" x2="826" y2="116" stroke="#00FF66" stroke-opacity="0.22" stroke-dasharray="3 3"/>

  <rect x="1" y="1" width="898" height="134" rx="10" fill="url(#scan)" pointer-events="none"/>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Dhanesh45 profile assets")
    parser.add_argument("--out-dir", default="assets", help="Output directory for generated assets")
    parser.add_argument("--contributions-file", default=None, help="Optional local JSON file of [[date, level], ...]")
    parser.add_argument("--total-contribs", type=int, default=None, help="Optional verified total contribution count")
    parser.add_argument("--stats-file", default=None, help="Optional local JSON file of GitHub user stats")
    parser.add_argument("--skip-snake", action="store_true", help="Skip generating fallback contribution-snake.svg")
    parser.add_argument("--skip-static", action="store_true", help="Skip static SVGs (divider, anime banner)")
    args = parser.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.contributions_file:
        raw = json.loads(pathlib.Path(args.contributions_file).read_text(encoding="utf-8"))
        days = [(d, int(l)) for d, l in raw]
        total_contribs = args.total_contribs if args.total_contribs is not None else sum(l for _, l in days)
    else:
        days, total_contribs = fetch_contributions()

    if args.stats_file:
        stats = json.loads(pathlib.Path(args.stats_file).read_text(encoding="utf-8"))
    else:
        stats = fetch_user_stats()

    generate_matrix_banner(out_dir / "matrix-banner.gif", total_contribs)
    generate_space_shooter(out_dir / "space-shooter.gif", days, total_contribs)
    generate_terminal_svg(out_dir / "terminal-intro.svg", stats)

    if not args.skip_snake:
        generate_contribution_snake_svg(out_dir / "contribution-snake.svg", days, total_contribs)
    if not args.skip_static:
        generate_divider_svg(out_dir / "cyber-divider.svg")
        generate_anime_svg(out_dir / "anime-banner.svg")


if __name__ == "__main__":
    main()
