"""Draw an animated reading guide for the profile's actual lab stack."""

from functools import lru_cache
from pathlib import Path
import math
import os

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1120, 488
INK = '#070e12'
PANEL = '#0c181d'
WHITE = '#eef6f2'
MUTED = '#b0c2be'
LIME = '#b9ff55'
CYAN = '#63d9cb'
RULE = '#294349'

GROUPS = (
    (('Network', 'defense'), CYAN, (
        ('Fortinet', 'Labs'), ('pfSense', 'Practice'), ('Huawei', 'Labs'), ('Cisco', 'Labs'),
    )),
    (('Monitoring', '& analysis'), LIME, (
        ('Wazuh', 'Monitoring'), ('Kibana', 'Log Analysis'), ('Security Onion', 'Defensive Labs'),
    )),
    (('Systems', '& ethical labs'), CYAN, (
        ('Windows Server', 'Practice'), ('Linux Server', 'Practice'), ('Kali Linux', 'Ethical Labs'),
    )),
)


@lru_cache(maxsize=None)
def font(size, weight):
    windows = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
    paths = {
        'regular': (windows / 'segoeui.ttf', 'DejaVuSans.ttf'),
        'bold': (windows / 'segoeuib.ttf', 'DejaVuSans-Bold.ttf'),
        'mono': (windows / 'consola.ttf', 'DejaVuSansMono.ttf'),
    }[weight]
    for path in paths:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def blend(start, finish, amount):
    amount = min(1, max(0, amount))
    first = bytes.fromhex(start.lstrip('#'))
    last = bytes.fromhex(finish.lstrip('#'))
    return tuple(round(a + (b - a) * amount) for a, b in zip(first, last))


def section_geometry(index, count):
    y = 144 + index * 108
    left, right, gutter = 242, 1084, 12
    columns = (right - left - gutter * (count - 1)) / count
    bounds = [
        (round(left + i * (columns + gutter)), y, round(left + i * (columns + gutter) + columns), y + 82)
        for i in range(count)
    ]
    return y, bounds


def draw_base():
    im = Image.new('RGB', (WIDTH, HEIGHT), INK)
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((1, 1, WIDTH - 2, HEIGHT - 2), radius=13, outline=RULE)
    draw.line((36, 1, 194, 1), fill=CYAN, width=2)
    draw.text((34, 29), 'My lab toolkit', font=font(48, 'bold'), fill=WHITE, anchor='lt')
    draw.text((36, 90), 'What I use to configure systems and investigate what I observe.',
              font=font(21, 'regular'), fill=MUTED, anchor='lt')
    draw.line((36, 122, 1084, 122), fill=RULE)
    draw.line((216, 162, 216, 417), fill=RULE, width=1)
    for i, (labels, _, cards) in enumerate(GROUPS):
        y, _ = section_geometry(i, len(cards))
        draw.text((36, y + 14), labels[0], font=font(26, 'bold'), fill=WHITE, anchor='lt')
        draw.text((36, y + 48), labels[1], font=font(20, 'regular'), fill=MUTED, anchor='lt')
        draw.line((201, y + 40, 242, y + 40), fill=RULE)
    return im


def draw_card(draw, box, caption, role, accent, strength):
    x, y, right, bottom = box
    outline = blend(RULE, accent, strength * 0.72)
    draw.rounded_rectangle(box, radius=7, fill=PANEL, outline=outline, width=1)
    draw.line((x + 14, y + 2, x + 38 + round(strength * 25), y + 2),
              fill=blend(RULE, accent, 0.3 + strength * 0.7), width=2)
    draw.text((x + 14, y + 20), caption, font=font(25, 'bold'), fill=WHITE, anchor='lt')
    draw.text((x + 14, y + 54), role, font=font(18, 'regular'),
              fill=blend(MUTED, accent, strength * 0.7), anchor='lt')


def draw_frame(base, progress=None):
    image = base.copy()
    draw = ImageDraw.Draw(image)
    active_group = int(progress * len(GROUPS)) if progress is not None else -1
    for index, (_, accent, cards) in enumerate(GROUPS):
        y, bounds = section_geometry(index, len(cards))
        active = index == active_group
        local = progress * len(GROUPS) - index if active else 0
        envelope = math.sin(local * math.pi) ** 0.7 if active else 0
        branch = blend(RULE, accent, 0.25 + envelope * 0.75)
        draw.line((201, y + 40, 235, y + 40), fill=branch, width=2)
        draw.ellipse((213, y + 37, 219, y + 43), fill=branch)
        for position, ((label, role), box) in enumerate(zip(cards, bounds)):
            cursor = local * (len(cards) + 0.3) - 0.15
            distance = abs(cursor - (position + 0.5))
            strength = max(0, 1 - distance / 1.07) * min(1, envelope * 1.7)
            draw_card(draw, box, label, role, accent, strength)
        if active:
            # A short underline guides the eye across this group in order.
            start, finish = bounds[0][0], bounds[-1][2]
            head = start + round((finish - start) * local)
            tail = max(start, head - 90)
            draw.line((tail, y + 89, head, y + 89), fill=branch, width=2)
    return image


def render_stack(output_dir):
    """Write the static and animated versions of the lab-stack artwork."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    base = draw_base()
    still = draw_frame(base)
    still.save(output / 'stack.png', optimize=True)

    frame_count = 66
    frames = [draw_frame(base, index / frame_count) for index in range(frame_count)]
    palette_source = Image.new('RGB', (WIDTH, HEIGHT * 4))
    for index, frame_index in enumerate((0, 11, 33, 55)):
        palette_source.paste(frames[frame_index], (0, HEIGHT * index))
    palette = palette_source.quantize(colors=160)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    indexed[0].save(output / 'stack.gif', save_all=True, append_images=indexed[1:],
                    duration=90, loop=0, optimize=True, disposal=1)
