#!/usr/bin/env python3
"""Rebuild the 2026 previews from the selected original media.

Requires Pillow and ffmpeg (or imageio-ffmpeg). Source caches are outside the repo.
"""
from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile
from urllib.request import Request, urlopen

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PERSONAL = ROOT.parent / 'fnzhan.github.io/files/publications'
CACHE = Path(tempfile.gettempdir()) / 'publications-2026'
SHOWREEL = Path(tempfile.gettempdir()) / 'lab-showreel/sources'
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'

# Indices refer to the existing 2026 list, whose author/title/venue text is preserved.
SPECS = [
    dict(index=0, name='TouchMeter', special='touchmeter', source='fnzhan.github.io/files/showreel/robotics-research-10s.mp4', description='Clean wrist RGB and optical touch with fully visible Gripper Closure and Tactile Response curves.'),
    dict(index=1, name='Agentic-Robotics', image='figure-1.png', source='https://arxiv.org/html/2611.39572v1/figures/chapter1/overview_v2.png', description='Original survey Figure 1: perception, action, planning, and feedback for cup placement.'),
    dict(index=2, name='RoboTeam', cached='roboteam-transport.mp4', source='https://changxuanfan.github.io/RoboTeam-media/clips/transport-large-l3.mp4', start=0, span=6, crop='crop=960:526:0:0', description='Multi-arm transport on the large L3 table, at source playback speed.'),
    dict(index=3, name='Neuro4D', special='neuro4d', source='https://openreview.net/attachment?id=iSO0piZCv7&name=supplementary_material', description='Neuro4D supplementary parkour and drifting-car reconstructions, three seconds each at source speed.'),
    dict(index=4, name='LiveAct', special='liveact-fast', cached='liveact-three.mp4', source='https://liveact-ai.github.io/static/video/p3_three_gen.mp4', description='Three-arm interaction at three times source speed, repeated twice.'),
    dict(index=5, name='T-WLA', personal='T-WLA.mp4', description='Egg manipulation with the synchronized tactile map.'),
    dict(index=6, name='RobotWorld', cached='robotworld-driving.mp4', source='https://robotworldai.github.io/assets/recordings/f1dc802d864004da50c1.mp4', start=2, span=8, description='Original courtyard driving course at source playback speed.'),
    dict(index=7, name='EgoACT', local='EgoACT-source.mp4', source='https://ego-act.github.io/demo.mp4', start=108, span=6, crop='crop=576:330:704:172', description='Generated microwave-and-fruit interaction; crop selects the generated output panel and removes presentation borders.'),
    dict(index=8, name='BudSplat', image='figure-8.png', source='https://arxiv.org/html/2610.38278v1/budsplat_qualitative_main_448x224.png', description='Original paper Figure 2: qualitative novel-view comparisons.'),
    dict(index=9, name='Act2See', personal='Act2See.mp4', description='Robot interaction with articulated furniture.'),
    dict(index=10, name='Stream3D', personal='Stream3D.mp4', duration=4, crop='crop=640:460:0:54', description='Four rotating reconstructed 3D objects, with the top and bottom white margins removed.'),
    dict(index=11, name='RAD', image='RAD-teaser.jpg', source='https://chang-xinhai.github.io/rad-website/assets/figures/teaser.jpg', description='Original project teaser: robot-captured object inspection and anomaly examples.'),
    dict(index=12, name='Visual-Generation', image='VisualGeneration.jpg', source='https://evolvinglmms-lab.github.io/Evolving-Visual-Generation/assets/figures/overview/fig_5levels_overview.jpg', description='Original survey overview of the five levels of visual generation.'),
    dict(index=13, name='GEM-4D', personal='GEM-4D.mp4', description='Real-robot manipulation and 4D world-model demonstrations.'),
    dict(index=14, name='GeCo', special='geco', source='https://geco-geoconsistency.github.io/', description='Generated-house video alongside its original GeCo fused inconsistency map, at source playback speed.'),
    dict(index=15, name='AVSplat', image='figure-15.png', source='https://arxiv.org/html/2609.05925v1/main_quali.png', description='Original paper Figure 2: dense-view rendering comparisons.'),
    dict(index=16, name='LiveEdit', special='liveedit', source='https://live-edit.github.io/', description='Edited white-cat and lavender-forest outputs, three seconds each at source playback speed.'),
    dict(index=17, name='EasyVFX', personal='EasyVFX.mp4', duration=4, description='Existing reference/result VFX preview slowed to four seconds.'),
    dict(index=18, name='FloWM', personal='FloWM.mp4', duration=4, description='Existing top-down and agent-view preview slowed to four seconds.'),
    dict(index=19, name='SandboxVLM', personal='SandboxVLM.mp4', duration=4, description='Existing abstract 3D spatial-reasoning preview slowed to four seconds.'),
    dict(index=20, name='RoboTAG', image='figure-20.png', source='https://arxiv.org/html/2511.07717v1/viz.png', description='Original paper Figure 3: estimated robot configurations overlaid on input views.'),
    dict(index=21, name='AREA3D', image='figure-21.png', source='https://arxiv.org/html/2512.05131v1/dataset_plot.png', description='Original paper Figure 6: object-centric and indoor scene reconstruction settings.'),
    dict(index=22, name='PAGE-4D', personal='PAGE-4D.mp4', start=1.5, span=6, duration=6, description='Six seconds of dynamic 4D reconstruction at source speed, excluding the early blank transition.'),
    dict(index=23, name='MuSASplat', image='figure-23.png', source='https://arxiv.org/html/2512.07165v1/qualitative_main_v3.png', crop_boxes=[(770, 64, 969, 261), (770, 684, 969, 881)], description='Original MuSASplat outputs: the red dining room and outdoor terrace, arranged side by side.'),
    dict(index=24, name='Feed-Forward-3D', personal_animation='FF3D.webp', duration=4, crop='crop=480:318:0:50', description='All 48 frames of the animated reconstruction preview over four seconds, with the static top white margin removed.'),
]


def ffmpeg_path():
    if shutil.which('ffmpeg'):
        return shutil.which('ffmpeg')
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


FF = ffmpeg_path()


def run(args):
    r = subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-4000:])


def info(path):
    r = subprocess.run([FF, '-hide_banner', '-i', str(path)], capture_output=True, text=True)
    match = re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)', r.stderr)
    if not match:
        raise RuntimeError(r.stderr)
    h, m, s = map(float, match.groups())
    return h * 3600 + m * 60 + s, 'Audio:' in r.stderr


def download(name, url):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    if not path.exists():
        with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=90) as src, path.open('wb') as dest:
            shutil.copyfileobj(src, dest)
    return path


def encode(inputs, filters, output, duration, complex_filter=False):
    command = [*inputs, '-filter_complex' if complex_filter else '-vf', filters]
    if complex_filter:
        command += ['-map', '[out]']
    run([*command, '-t', str(duration), '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19',
         '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output)])


def encode_animation(source, output, duration, crop=None):
    """Decode every animated WebP/GIF frame; ffmpeg cannot decode animated WebP."""
    image = Image.open(source)
    with tempfile.TemporaryDirectory(prefix='publication-animation-') as directory:
        directory = Path(directory)
        for i in range(image.n_frames):
            image.seek(i)
            image.convert('RGB').save(directory / f'{i:04d}.png')
        filters = ([crop] if crop else []) + ['fps=30', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', 'setsar=1']
        encode(['-framerate', str(image.n_frames / duration), '-i', str(directory / '%04d.png')],
               ','.join(filters), output, duration)


def paired_preview(image, crop_boxes):
    """Arrange two original result crops in a compact landscape figure."""
    canvas = Image.new('RGB', (804, 400), 'white')
    for i, box in enumerate(crop_boxes):
        tile = ImageOps.fit(image.crop(box), (400, 400), method=Image.Resampling.LANCZOS)
        canvas.paste(tile, (i * 404, 0))
    return canvas


def build(spec):
    name = spec['name']
    if 'image' in spec or 'personal_image' in spec:
        source = PERSONAL / spec['personal_image'] if 'personal_image' in spec else download(spec['image'], spec['source'])
        image = Image.open(source).convert('RGB')
        if spec.get('crop_boxes'):
            image = paired_preview(image, spec['crop_boxes'])
        image.thumbnail((1440, 1440), Image.Resampling.LANCZOS)
        output = OUT / (name + ('-landscape' if spec.get('crop_boxes') else '') + '.webp')
        image.save(output, quality=94)
        return {**spec, 'kind': 'image', 'file': output.name, 'width': image.width, 'height': image.height}

    output = OUT / (name + '.mp4')
    if 'personal_animation' in spec:
        encode_animation(PERSONAL / spec['personal_animation'], output, spec['duration'], spec.get('crop'))
    elif spec.get('special') == 'liveact-fast':
        source = SHOWREEL / spec['cached']
        if not source.exists():
            source = download(spec['cached'], spec['source'])
        encode(['-i', str(source)],
               'trim=duration=8,setpts=(PTS-STARTPTS)/3,crop=594:540:216:0,fps=30,setsar=1,loop=loop=1:size=80:start=0',
               output, 160 / 30)
    elif spec.get('special') == 'neuro4d':
        # Extract these original videos from the authorized OpenReview ZIP into CACHE.
        names = ['davis_parkour_s0.mp4', 'davis_drift-turn_s0.mp4']
        inputs, filters = [], []
        for i, filename in enumerate(names):
            source = CACHE / filename
            if not source.exists():
                raise FileNotFoundError(f'Extract {filename} from {spec["source"]} into {CACHE}')
            inputs += ['-ss', '2', '-t', '3', '-i', str(source)]
            filters.append(f'[{i}:v]setpts=PTS-STARTPTS,crop=740:620:1140:140,scale=592:496,fps=30,setsar=1,'
                           'drawbox=x=0:y=0:w=iw:h=32:color=black@0.5:t=fill,'
                           f"drawtext=fontfile='{FONT}':text='Neuro4D':fontsize=20:fontcolor=white:x=(w-tw)/2:y=5[v{i}]")
        filters.append('[v0][v1]concat=n=2:v=1:a=0[out]')
        encode(inputs, ';'.join(filters), output, 6, True)
        spec = {**spec, 'source_videos': names, 'start': 2, 'span_per_scene': 3,
                'crop': '740:620:1140:140 (Neuro4D output panel only)'}
    elif spec.get('special') == 'touchmeter':
        source = PERSONAL.parent / 'showreel/robotics-research-10s.mp4'
        encode(['-i', str(source)], 'crop=744:454:668:20,fps=30,setsar=1', output, 5)
    elif spec.get('special') == 'geco':
        source_url = 'https://geco-geoconsistency.github.io/static/videos/house/deform_house_source.mp4'
        map_url = 'https://geco-geoconsistency.github.io/static/videos/house/deform_house_all.mp4'
        source = download('GeCo-source.mp4', source_url)
        heatmap = download('GeCo-map.mp4', map_url)
        filters = []
        for i, label in enumerate(['Video', 'GeCo map']):
            filters.append(f'[{i}:v]setpts=PTS-STARTPTS,fps=30,crop=480:480:120:0,scale=240:240,setsar=1,'
                           f'drawbox=x=0:y=0:w=iw:h=24:color=black@0.5:t=fill,'
                           f"drawtext=fontfile='{FONT}':text='{label}':fontsize=14:fontcolor=white:x=(w-tw)/2:y=5[v{i}]")
        filters.append('[v0][v1]hstack=inputs=2[out]')
        encode(['-i', str(source), '-i', str(heatmap)], ';'.join(filters), output, 6, True)
        spec = {**spec, 'source_videos': [source_url, map_url]}
    elif spec.get('special') == 'liveedit':
        sources = ['https://live-edit.github.io/assets/liveedit/keynote/' + n + '_ours.mp4' for n in ['cat', 'forest']]
        inputs, filters = [], []
        for i, (scene, url) in enumerate(zip(['cat', 'forest'], sources)):
            source = download('LiveEdit-' + scene + '.mp4', url)
            inputs += ['-ss', '1', '-t', '3', '-i', str(source)]
            filters.append(f'[{i}:v]setpts=PTS-STARTPTS,fps=30,scale=640:360:force_original_aspect_ratio=increase,crop=640:360,setsar=1[v{i}]')
        filters.append('[v0][v1]concat=n=2:v=1:a=0[out]')
        encode(inputs, ';'.join(filters), output, 6, True)
        spec = {**spec, 'source_videos': sources}
    else:
        source = PERSONAL / spec['personal'] if 'personal' in spec else SHOWREEL / spec['cached'] if 'cached' in spec else download(spec['local'], spec['source'])
        if not source.exists():
            source = download(spec.get('cached', spec.get('local')), spec['source'])
        original_duration, has_audio = info(source)
        if 'personal' in spec and not spec.get('duration') and not spec.get('trim') and 4 <= original_duration <= 8 and not has_audio:
            shutil.copyfile(source, output)
        else:
            span = spec.get('span', spec.get('trim', original_duration))
            duration = spec.get('duration', span)
            filters = [f'setpts=(PTS-STARTPTS)*{duration}/{span}', 'fps=30']
            if spec.get('crop'):
                filters.append(spec['crop'])
            filters += ["scale='min(960,iw)':-2", 'setsar=1', 'tpad=stop_mode=clone:stop_duration=0.1']
            encode(['-ss', str(spec.get('start', 0)), '-t', str(span), '-i', str(source)], ','.join(filters), output, duration)
    duration, has_audio = info(output)
    assert 4 <= duration <= 8 and not has_audio, (name, duration, has_audio)
    poster = OUT / (name + '.jpg')
    run(['-ss', '1', '-i', str(output), '-frames:v', '1', '-q:v', '2', str(poster)])
    return {**spec, 'kind': 'video', 'file': output.name, 'poster': poster.name, 'duration_seconds': duration}


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for spec in SPECS:
        record = build(spec)
        records.append(record)
        print(record['name'], record['kind'], record.get('duration_seconds', ''), flush=True)
    (OUT / 'manifest.json').write_text(json.dumps(records, indent=2) + '\n')
