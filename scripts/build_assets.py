"""Build the profile's portraits, animated illustrations, and contact badges."""

import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from journey import render_journey
from sections import render_sections
from stack import render_stack


W, H = 1120, 480
INK = '#080e12'
WHITE = '#f4f6ed'
MUTED = '#b0c0bd'
RULE = '#294143'
CYAN = '#70ddd5'
LIME = '#b9ff55'
PARCHMENT = '#dbe7b7'
PORTRAIT = (642, 34, 1066, 446)
BINARY = '0100101100101100'


@lru_cache(maxsize=None)
def font(size, style='body'):
    windows = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
    fonts = {
        'body': ('segoeui.ttf', 'DejaVuSans.ttf', 'Arial.ttf'),
        'title': ('segoeuib.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf'),
        'mono': ('consola.ttf', 'DejaVuSansMono.ttf', 'Menlo.ttc'),
        'serif': ('georgiai.ttf', 'DejaVuSerif-Italic.ttf', 'Georgia Italic.ttf'),
    }
    folders = (windows, Path('/usr/share/fonts/truetype/dejavu'),
               Path('/System/Library/Fonts/Supplemental'), Path('/System/Library/Fonts'))
    for folder in folders:
        for name in fonts[style]:
            candidate = folder / name
            if candidate.is_file():
                return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def text(draw, xy, value, size, style='body', color=WHITE, anchor='lt'):
    draw.text(xy, value, fill=color, font=font(size, style), anchor=anchor)


def title_size(draw, names, size, available):
    while max(draw.textlength(name, font=font(size, 'title')) for name in names) > available:
        size -= 1
    return size


def rounded_mask(width, height, radius):
    mask = Image.new('L', (width, height))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius, fill=255)
    return mask


def cover_base(artwork):
    image = Image.new('RGB', (W, H), INK)
    wash = Image.new('RGB', (W, 1))
    wash.putdata([(8, 14 + round(10 * x / W), 18 + round(9 * x / W)) for x in range(W)])
    image.paste(wash.resize((W, H)), (0, 0))
    draw = ImageDraw.Draw(image)
    left, top, right, bottom = PORTRAIT
    size = (right - left, bottom - top)
    portrait = ImageOps.fit(artwork, size, centering=(0.5, 0.42), method=Image.Resampling.LANCZOS)
    image.paste(portrait, (left, top), rounded_mask(*size, radius=15))
    draw.rounded_rectangle(PORTRAIT, radius=15, outline='#3b5353')

    draw.line((57, 408, 559, 408), fill=RULE)
    draw.line((57, 408, 106, 408), fill=CYAN, width=2)
    text(draw, (58, 48), 'Hola, I’m', 45, 'serif', PARCHMENT)
    names = ('John Marcos', 'Pérez Cáceres')
    name_size = title_size(draw, names, 84, 540)
    text(draw, (51, 126), names[0], name_size, 'title')
    text(draw, (51, 208), names[1], name_size, 'title')
    text(draw, (56, 318), 'Blue Team', 30, 'title', CYAN)
    role_end = round(56 + draw.textlength('Blue Team', font=font(30, 'title')))
    draw.ellipse((role_end + 17, 333, role_end + 22, 338), fill=MUTED)
    text(draw, (role_end + 37, 318), 'Ethical Hacking', 30, 'title')
    text(draw, (57, 369), 'Cybersecurity student in the Dominican Republic', 20, 'body', MUTED)
    text(draw, (57, 428), '@trololingo', 19, 'mono', MUTED)
    text(draw, (1043, 54), '01', 40, 'mono', LIME, 'rt')
    return image


def cover_frame(base, phase):
    image = base.copy()
    draw = ImageDraw.Draw(image)
    # Write the underline on the entry stroke and let it recede slowly.
    sweep = (1 - math.cos(math.tau * phase)) / 2
    trace = [(65 + n, 103 - math.sin(n / 28) * 2.0 - n * 0.032) for n in range(170)]
    draw.line(trace, fill='#34473b', width=1)
    draw.line(trace[:round(9 + 160 * sweep)], fill=PARCHMENT, width=2)

    # Binary travels in the outer gutter, leaving the eyes and face offered by the photo visible.
    for row in range(13):
        distance = (phase * 13 - row) % 13
        color = LIME if distance < 0.65 else '#69aa91' if distance < 2.6 else '#375856'
        digit = BINARY[(row + int(distance < 1.2)) % len(BINARY)]
        text(draw, (1090, 62 + row * 29), digit, 15, 'mono', color, 'mt')

    corner = round(22 + 38 * sweep)
    draw.line(((642, 34 + corner), (642, 48), (656, 34), (642 + corner, 34)), fill=CYAN, width=2)
    draw.line(((1066 - corner, 446), (1052, 446), (1066, 432), (1066, 446 - corner)), fill=LIME, width=2)
    return image


NOTES = (
    ('AT ITLA', 'Cybersecurity student', 'Networks, operating systems and information security.', CYAN),
    ('NEXT STEP', 'Junior cybersecurity / SOC', 'Defensive work grounded in evidence.', LIME),
    ('WHEN I CODE', 'Python · Intermediate', 'Small scripts, utilities and desktop interfaces.', CYAN),
)


def focus_frame(phase):
    image = Image.new('RGB', (W, 370), INK)
    draw = ImageDraw.Draw(image)
    text(draw, (57, 50), 'What I’m', 43, 'serif', PARCHMENT)
    text(draw, (54, 111), 'working', 59, 'title')
    text(draw, (54, 177), 'toward', 59, 'title')
    text(draw, (58, 292), 'Ethical & defensive', 23, 'body', MUTED)
    draw.line((381, 42, 381, 337), fill=RULE)
    cursor = phase * len(NOTES)
    for index, (label, headline, note, accent) in enumerate(NOTES):
        y = 40 + index * 102
        progress = min(1, max(0, cursor - index))
        strength = math.sin(math.pi * progress) ** 0.5
        draw.line((416, y + 79, 1062, y + 79), fill=RULE)
        if strength:
            size = round(18 + 432 * strength)
            draw.line((416, y + 79, 416 + size, y + 79), fill=accent, width=2)
            draw.ellipse((378, y + 29, 384, y + 35), fill=accent)
        text(draw, (417, y + 1), label, 14, 'mono', accent)
        text(draw, (416, y + 21), headline, 30, 'title')
        text(draw, (416, y + 55), note, 18, 'body', MUTED)
    return image


def save_pair(assets, name, render, count, duration):
    images = [render(index / count) for index in range(count)]
    images[0].save(assets / f'{name}.png', optimize=True)
    palette = images[count // 4].quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    frames = [image.quantize(palette=palette, dither=Image.Dither.NONE) for image in images]
    frames[0].save(assets / f'{name}.gif', save_all=True, append_images=frames[1:],
                   duration=duration, loop=0, optimize=True, disposal=1)


def render_avatar(assets, artwork):
    margin = artwork.width // 11
    crop = (margin, margin, artwork.width - margin, artwork.height - margin)
    image = artwork.crop(crop).resize((500, 500), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(image)
    draw.line((365, 378, 405, 378), fill='#406e67')
    text(draw, (413, 366), '01', 27, 'mono', LIME)
    image.save(assets / 'avatar.png', optimize=True)


def render_badges(assets):
    badges = (
        ('github', 'GitHub', '@trololingo', '#a9e7dd'),
        ('linkedin', 'LinkedIn', 'John Marcos Pérez', '#81c1ff'),
        ('whatsapp', 'WhatsApp', '+1 809-942-2133', '#82e7ad'),
    )
    for name, service, detail, accent in badges:
        badge = Image.new('RGBA', (432, 116))
        draw = ImageDraw.Draw(badge)
        draw.rounded_rectangle((1, 1, 430, 114), radius=20, fill='#0d191f', outline=accent)
        draw.line((27, 28, 27, 87), fill=accent, width=4)
        text(draw, (49, 20), service, 31, 'title', accent)
        text(draw, (49, 62), detail, 26, 'body')
        draw.line(((370, 72), (393, 49), (379, 49)), fill=accent, width=3)
        draw.line((393, 49, 393, 63), fill=accent, width=3)
        badge.save(assets / f'{name}.png', optimize=True)


def main():
    assets = Path(__file__).resolve().parents[1] / 'assets'
    with Image.open(assets / 'cover-portrait.jpg') as source:
        artwork = source.convert('RGB')
    cover = cover_base(artwork)
    save_pair(assets, 'identity', lambda phase: cover_frame(cover, phase), 70, 80)
    save_pair(assets, 'focus', focus_frame, 48, 105)
    render_avatar(assets, artwork)
    render_badges(assets)
    render_sections(assets)
    render_stack(assets)
    render_journey(assets)


if __name__ == '__main__':
    main()
