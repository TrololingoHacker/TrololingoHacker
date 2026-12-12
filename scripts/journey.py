"""Draw a handwritten profile feature about education and experience."""

import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH = 1120
HEIGHT = 432
PAPER = (8, 17, 20)
INK = '#f2f8f4'
MUTED = '#aac0bd'
CYAN = (114, 219, 203)
LIME = (191, 238, 141)

# Loose pen strokes rather than a timeline. Each topic has its own annotation.
HEADING_MARK = (((67, 130), (93, 128), (128, 128), (164, 126), (213, 125),
                 (263, 126), (310, 125), (359, 127), (405, 125), (452, 126)),)
BOOK = (((456, 193), (471, 189), (489, 190), (507, 196), (507, 232),
         (487, 228), (470, 227), (455, 232), (456, 193)),
        ((507, 196), (523, 190), (539, 192), (553, 198), (553, 233),
         (539, 229), (522, 228), (507, 232)),
        ((468, 206), (479, 204), (492, 206)),
        ((468, 216), (479, 214), (492, 216)))
NETWORK = (((994, 222), (1007, 195), (1036, 196), (1055, 223), (1025, 228),
            (1007, 195)),
           ((1036, 196), (1025, 228), (994, 222)),
           ((990, 220), (993, 216), (998, 217), (1000, 223), (997, 227), (992, 226), (990, 220)),
           ((1032, 194), (1035, 190), (1040, 192), (1042, 198), (1037, 201), (1033, 199), (1032, 194)),
           ((1051, 221), (1053, 217), (1058, 219), (1060, 224), (1057, 229), (1053, 227), (1051, 221)))
STUDY_MARK = (((67, 326), (97, 323), (129, 325), (178, 324), (216, 322), (257, 324), (298, 323)),)
INTERNSHIP_MARK = (((588, 325), (621, 323), (660, 325), (704, 323), (744, 325), (788, 323), (834, 324)),)


@lru_cache(maxsize=None)
def font(size, style):
    windows = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
    linux = Path('/usr/share/fonts/truetype/dejavu')
    mac = Path('/System/Library/Fonts/Supplemental')
    candidates = {
        'hand': ('Inkfree.ttf', 'DejaVuSerif-Italic.ttf', 'Bradley Hand Bold.ttf'),
        'title': ('segoeuib.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf'),
        'body': ('segoeui.ttf', 'DejaVuSans.ttf', 'Arial.ttf'),
        'label': ('consola.ttf', 'DejaVuSansMono.ttf', 'Courier New.ttf'),
    }
    for folder, name in zip((windows, linux, mac), candidates[style]):
        candidate = folder / name
        if candidate.is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def fitted_text(draw, xy, label, size, style, fill, available):
    while draw.textlength(label, font=font(size, style)) > available:
        size -= 1
    draw.text(xy, label, font=font(size, style), fill=fill, anchor='lt')


def draw_page():
    page = Image.new('RGB', (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(page)
    draw.line((19, 165, WIDTH - 19, 165), fill='#2c4748', width=2)
    for y in (235, 277, 319, 361, 403):
        draw.line((19, y, WIDTH - 19, y), fill='#12282c')
    draw.line((566, 186, 563, 269, 564, 344, 562, 401), fill='#324949', width=1)

    fitted_text(draw, (62, 44), 'Learning by doing', 78, 'hand', INK, 936)
    draw.text((67, 198), 'STUDIES · DOMINICAN REPUBLIC', font=font(23, 'label'), fill=CYAN, anchor='lt')
    draw.text((588, 198), 'FIELD EXPERIENCE', font=font(23, 'label'), fill=LIME, anchor='lt')

    fitted_text(draw, (65, 241), 'ITLA', 51, 'title', INK, 449)
    fitted_text(draw, (586, 241), 'Banco Promerica', 51, 'title', INK, 469)
    fitted_text(draw, (67, 296), 'Cybersecurity student', 29, 'title', CYAN, 454)
    fitted_text(draw, (588, 296), 'Cybersecurity internship', 29, 'title', LIME, 467)
    for x, lines in ((67, ('Networks, operating systems', 'and information security')),
                     (588, ('Exposure to networks and', 'information security'))):
        for line_index, line in enumerate(lines):
            fitted_text(draw, (x, 347 + line_index * 36), line, 30, 'body', MUTED, 460)
    return page


def ink_stroke(draw, strokes, progress, fill, thickness):
    segments = [(a, b, math.dist(a, b)) for stroke in strokes for a, b in zip(stroke, stroke[1:])]
    remaining = sum(length for _, _, length in segments) * progress
    for start, end, length in segments:
        if remaining <= 0:
            break
        ratio = min(remaining / length, 1)
        tip = tuple(a + (b - a) * ratio for a, b in zip(start, end))
        draw.line((start, tip), fill=fill, width=thickness)
        if ratio < 1:
            x, y = tip
            draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=fill)
        remaining -= length


def smoothstep(frame, start, end):
    fraction = max(0, min((frame - start) / (end - start), 1))
    return fraction * fraction * (3 - 2 * fraction)


def draw_frame(page, frame):
    image = page.copy()
    draw = ImageDraw.Draw(image)
    opacity = 1 - smoothstep(frame, 49, 61)
    for strokes, start, end, color, thickness in (
        (HEADING_MARK, 0, 13, CYAN, 3),
        (BOOK, 7, 23, CYAN, 2),
        (STUDY_MARK, 17, 29, CYAN, 2),
        (NETWORK, 19, 35, LIME, 2),
        (INTERNSHIP_MARK, 28, 41, LIME, 2),
    ):
        ink = tuple(round(bg + opacity * (fg - bg)) for bg, fg in zip(PAPER, color))
        ink_stroke(draw, strokes, smoothstep(frame, start, end), ink, thickness)
    return image


def render_journey(output_dir):
    """Write the animated profile note and its still poster."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    page = draw_page()
    poster = draw_frame(page, 45)
    poster.save(output / 'journey.png', optimize=True)

    palette = poster.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    frames = [draw_frame(page, frame).quantize(palette=palette, dither=Image.Dither.NONE)
              for frame in range(62)]
    frames[0].save(output / 'journey.gif', save_all=True, append_images=frames[1:],
                   duration=95, loop=0, optimize=True, disposal=1)
