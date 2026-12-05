"""White handwritten tavern lyrics with independent waveform ornaments."""
from pathlib import Path
import shutil

from PIL import Image, ImageDraw

INK = 'FCF9F3'
SAFE = (0.10, 0.07, 0.84, 0.82)


def prepare_font(assets):
    from fontTools.ttLib import TTFont
    from handwritten_style import font_source
    folder = assets / 'fonts'
    folder.mkdir(exist_ok=True)
    target = folder / 'Tavern-XingkaiSC-Light.ttf'
    face = TTFont(font_source(), fontNumber=2)
    try:
        face.save(target)
    finally:
        face.close()
    return target


def wave_asset(assets):
    """Draw five slender bars; their height pattern reads as a small audio wave."""
    target = assets / '酒馆声纹.png'
    if target.exists():
        return target
    image = Image.new('RGBA', (140, 88))
    draw = ImageDraw.Draw(image)
    heights = (22, 42, 67, 42, 22)
    for index, height in enumerate(heights):
        x = 18 + index * 26
        y = 44 - height / 2
        draw.rounded_rectangle((x, y, x+7, y+height), radius=3,
                               fill=(252, 249, 243, 225))
    image.save(target)
    return target


def add_wave_tracks(timeline, song, length, assets, target, frame, text_bounds):
    from export_jianying import WIDTH, HEIGHT, segment, transform, fades
    from lyric_timing import DEFAULT_CAPTION_FADE, draft_caption_events, fade_length

    if song.get('style') != 'tavern_wave':
        return
    source = wave_asset(assets)
    copied = assets / source.name
    if copied != source:
        shutil.copy2(source, copied)
    material = timeline.add('videos', type='photo', width=140, height=88,
                            duration=10800000000, has_audio=False, category_name='local',
                            path=str(target / 'materials' / source.name),
                            material_name=source.name, material_id='', crop={},
                            check_flag=62978047, stable={'time_range': {}},
                            matting={'path': ''}, video_algorithm={'path': ''})
    font = next((Path(m['font_path']) for m in timeline.materials['texts']
                 if m.get('font_path', '').endswith('Tavern-XingkaiSC-Light.ttf')), None)
    if font is None:
        raise ValueError('酒馆声纹手写缺少歌词字体。')
    tracks = ([], [])
    icon_width = .043
    half = icon_width / 2
    for cue, start, end in draft_caption_events(song, length, timeline.data.get('fps', 30.0)):
        value = cue['text'].strip()
        if '\n' in value:
            raise ValueError('酒馆声纹手写须按单行唱词分句。')
        y = cue.get('y', .77)
        _, bounds = text_bounds(value, .47, y, 9.2, font)
        centers = (bounds[0] - .035, bounds[2] + .035)
        icon_height = icon_width * WIDTH * 88 / 140 / HEIGHT
        for i, x in enumerate(centers):
            if not (SAFE[0] <= x-half and x+half <= SAFE[2] and
                    SAFE[1] <= y-icon_height/2 and y+icon_height/2 <= SAFE[3]):
                raise ValueError(f'音波超出安全框；请缩短歌词或改用更短的乐句：{value}')
            item = segment(material, frame(start), min(frame(end), length), 0,
                           transform(2*x-1, 1-2*y, icon_width), 0, timeline.video_refs)
            item['clip']['alpha'] = 1.0
            duration = fade_length(song.get('caption_fade', .15), end-start)
            if duration and end-start > duration*2:
                item['common_keyframes'] = fades(end-start, duration, duration)
            tracks[i].append(item)
    timeline.track('video', '字幕左侧 · 声纹', tracks[0])
    timeline.track('video', '字幕右侧 · 声纹', tracks[1])
