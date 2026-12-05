"""Cinematic black bars with editable white ink typography."""
from pathlib import Path

from PIL import Image, ImageDraw

INK = 'FCFAF5'
SAFE = (0.04, 0.05, 0.96, 0.97)
TOP_BAR = 0.11
BOTTOM_BAR = 0.89


def prepare_fonts(assets, english_font, brush_font_path=None):
    from redwhite_style import prepare_font as brush_font
    from tavern_wave_style import prepare_font as lyric_font
    return lyric_font(assets), english_font, brush_font(assets, brush_font_path)


def matte_asset(assets, width, height):
    path = assets / '暗幕黑边.png'
    image = Image.new('RGBA', (width, height))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, round(height * TOP_BAR)), fill=(0, 0, 0, 255))
    draw.rectangle((0, round(height * BOTTOM_BAR), width, height), fill=(0, 0, 0, 255))
    image.save(path)
    return path


def add_matte_track(timeline, length, assets, target, width, height):
    from export_jianying import segment, transform
    source = matte_asset(assets, width, height)
    material = timeline.add('videos', type='photo', width=width, height=height,
                            duration=10800000000, has_audio=False, category_name='local',
                            path=str(target / 'materials' / source.name),
                            material_name=source.name, material_id='', crop={},
                            check_flag=62978047, stable={'time_range': {}},
                            matting={'path': ''}, video_algorithm={'path': ''})
    item = segment(material, 0, length, 0, transform(), 0, timeline.video_refs)
    item['clip']['alpha'] = 1.0
    timeline.track('video', '包装 · 电影黑边', [item])
