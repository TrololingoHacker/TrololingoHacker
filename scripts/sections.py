"""Animated editorial illustrations for practice areas and selected projects."""

import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH = 1120
INK = '#0b1116'
PAPER = '#f0f5ed'
MUTED = '#a0b7b9'
RULE = '#293a40'
CYAN = '#75ded8'
LIME = '#c1f66d'

PRACTICE = (
    ('Network defense', 'Firewalls, routing and segmentation', CYAN),
    ('Blue Team monitoring', 'Log analysis and event review', LIME),
    ('Systems administration', 'Windows and Linux server practice', CYAN),
    ('Ethical hacking', 'Authorized labs and responsible testing', LIME),
)

SYMBOLS = (
    (
        ((-32, -32), (0, 0), (35, -32)),
        ((0, 0), (0, 35)),
        ((-45, -34), (-34, -45), (-22, -34), (-34, -22), (-45, -34)),
        ((24, -34), (36, -45), (48, -34), (36, -22), (24, -34)),
        ((-10, 38), (0, 28), (10, 38), (0, 48), (-10, 38)),
    ),
    (
        ((16, -43), (-38, -43), (-38, 39), (26, 39), (26, 17)),
        ((-23, -22), (8, -22)), ((-23, -5), (-2, -5)), ((-23, 12), (-5, 12)),
        ((17, -24), (32, -24), (43, -13), (43, 2), (32, 13), (17, 13),
         (6, 2), (6, -13), (17, -24)), ((38, 8), (54, 25)),
    ),
    (
        ((-42, -38), (42, -38), (42, -8), (-42, -8), (-42, -38)),
        ((-42, 7), (42, 7), (42, 37), (-42, 37), (-42, 7)),
        ((-28, -23), (-20, -23)), ((-28, 22), (-20, 22)),
        ((13, -23), (28, -23)), ((13, 22), (28, 22)),
    ),
    (
        ((0, -49), (42, -31), (41, 8), (26, 29), (0, 46), (-26, 29),
         (-41, 8), (-42, -31), (0, -49)),
        ((-19, -2), (-5, 13), (20, -14)),
    ),
)


@lru_cache(maxsize=None)
def font(size, bold=False, mono=False):
    win = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
    linux = Path('/usr/share/fonts/truetype/dejavu')
    mac = Path('/System/Library/Fonts/Supplemental')
    if mono:
        candidates = (win / 'consola.ttf', linux / 'DejaVuSansMono.ttf', mac / 'Courier New.ttf')
    elif bold:
        candidates = (win / 'segoeuib.ttf', linux / 'DejaVuSans-Bold.ttf', mac / 'Arial Bold.ttf')
    else:
        candidates = (win / 'segoeui.ttf', linux / 'DejaVuSans.ttf', mac / 'Arial.ttf')
    for candidate in candidates:
        if candidate.is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def label(draw, point, value, size, *, fill=PAPER, bold=False, mono=False, anchor='lt'):
    draw.text(point, value, font=font(size, bold, mono), fill=fill, anchor=anchor)


def panel(height):
    image = Image.new('RGB', (WIDTH, height), INK)
    draw = ImageDraw.Draw(image)
    return image, draw


def mix(start, end, amount):
    start_rgb, end_rgb = (bytes.fromhex(color[1:]) for color in (start, end))
    return tuple(round(a + (b - a) * amount) for a, b in zip(start_rgb, end_rgb))


def mark(draw, x, y, radius, fill):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill)


def trace(draw, points, progress, fill):
    """Draw a progressively longer portion of an open or closed line."""
    if progress <= 0:
        return
    distances = [math.dist(a, b) for a, b in zip(points, points[1:])]
    remaining = sum(distances) * progress
    visible = [points[0]]
    for start, end, distance in zip(points, points[1:], distances):
        if remaining < distance:
            fraction = remaining / distance
            visible.append(tuple(a + (b - a) * fraction for a, b in zip(start, end)))
            break
        visible.append(end)
        remaining -= distance
    draw.line(visible, fill=fill, width=4, joint='curve')


def practice_frame(frame=0, still=False):
    image, draw = panel(414)
    chapter = frame // 14
    phase = frame % 14 / 13
    color = PRACTICE[chapter][2]
    label(draw, (47, 37), 'How I practice', 46, bold=True)
    draw.line((48, 97, 1072, 97), fill=RULE)

    center_x, center_y = 253, 246
    for radius in (91, 113):
        draw.ellipse((center_x - radius, center_y - radius, center_x + radius,
                      center_y + radius), outline='#263a41')
    draw.line((center_x, 124, center_x, 369), fill='#192b33')
    draw.line((130, center_y, 375, center_y), fill='#192b33')
    for index in range(4):
        angle = -math.pi / 2 + index * math.pi / 2
        mark(draw, center_x + 113 * math.cos(angle), center_y + 113 * math.sin(angle),
             5 if index == chapter else 3, color if index == chapter else RULE)

    progress = 1 if still else min(1, phase * 1.9)
    for line in SYMBOLS[chapter]:
        points = [(center_x + x, center_y + y) for x, y in line]
        draw.line(points, fill='#325258', width=3, joint='curve')
        trace(draw, points, progress, color)

    draw.line((469, 133, 469, 370), fill=RULE)
    for index, (title, summary, accent) in enumerate(PRACTICE):
        top = 112 + 70 * index
        active = index == chapter
        if active:
            draw.polygon(((469, top + 17), (477, top + 25), (469, top + 33),
                          (461, top + 25)), fill=accent)
        else:
            mark(draw, 469, top + 25, 4, '#536e71')
        label(draw, (510, top + 4), title, 31, fill=accent if active else PAPER, bold=True)
        label(draw, (511, top + 40), summary, 22, fill=MUTED)
    return image


def letters(draw, progress):
    center_y = 164
    x_left = 230 - 28 * progress
    x_right = 332 + 28 * progress
    label(draw, (x_left, center_y), '{', 94, fill='#376e73', mono=True, anchor='mm')
    label(draw, (x_right, center_y), '}', 94, fill=CYAN, mono=True, anchor='mm')
    label(draw, (281, center_y + 11 - 22 * progress), 'Aa', 45, fill=CYAN, mono=True, anchor='mm')


def curiosity(draw, phase):
    x, y = 829, 164
    wide = 70 + 6 * math.sin(phase)
    color = mix('#425031', LIME, 0.55 + 0.38 * math.sin(phase + 1))
    draw.arc((x - wide, y - 51, x + wide, y + 51), 29, 148, fill=color, width=3)
    draw.arc((x - wide, y - 51, x + wide, y + 51), 212, 327, fill=color, width=3)
    label(draw, (x, y + 3 * math.sin(phase + 1)), '?', 83, fill=LIME, mono=True, anchor='mm')
    for index in range(3):
        offset = phase + math.tau * index / 3
        drift = math.cos(offset)
        mark(draw, x + 87 * drift, y + 37 * math.sin(offset),
             2 + 1.4 * (drift + 1), '#91b451')


def projects_frame(frame=0):
    image, draw = panel(350)
    label(draw, (47, 36), "What I've built", 46, bold=True)
    draw.line((48, 96, 1072, 96), fill=RULE)
    draw.line((558, 113, 558, 313), fill=RULE)
    phase = math.tau * frame / 48
    letters(draw, (math.sin(phase) + 1) / 2)
    curiosity(draw, phase)
    label(draw, (281, 237), 'Text encoder', 36, bold=True, anchor='mt')
    label(draw, (281, 284), 'Transforming text in the browser', 22, fill=MUTED, anchor='mt')
    label(draw, (829, 237), 'Secret number game', 36, bold=True, anchor='mt')
    label(draw, (829, 284), 'Learning game logic through clues', 22, fill=MUTED, anchor='mt')
    return image


def save_gif(path, frames, duration):
    sample = Image.new('RGB', (448, 256))
    for index in range(8):
        frame = frames[index * len(frames) // 8]
        sample.paste(frame.resize((112, 128)), (index % 4 * 112, index // 4 * 128))
    palette = sample.quantize(colors=192, method=Image.Quantize.MEDIANCUT)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=duration,
                    loop=0, optimize=True, disposal=1)


def render_sections(output_dir):
    """Write the illustrated practice and project GIF and PNG assets."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    practice_frame(still=True).save(output / 'practice.png', optimize=True)
    projects_frame().save(output / 'projects.png', optimize=True)
    practice = [practice_frame(frame) for frame in range(56)]
    projects = [projects_frame(frame) for frame in range(48)]
    save_gif(output / 'practice.gif', practice, [220 if frame % 14 == 13 else 90 for frame in range(56)])
    save_gif(output / 'projects.gif', projects, 95)
