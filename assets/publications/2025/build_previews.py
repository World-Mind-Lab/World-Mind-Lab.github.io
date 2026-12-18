#!/usr/bin/env python3
"""Rebuild the 2025 previews from original personal/project media."""
from pathlib import Path
import importlib.util
import json
import tempfile

from PIL import Image

OUT = Path(__file__).resolve().parent
module = importlib.util.spec_from_file_location('previews_2026', OUT.parent / '2026/build_previews.py')
common = importlib.util.module_from_spec(module)
module.loader.exec_module(common)
CACHE = Path(tempfile.gettempdir()) / 'publications-update-2025'
common.CACHE = CACHE

SPECS = [
    dict(index=0, name='3DPR', personal_animation='3DPR.webp', duration=4, crop='crop=480:376:0:40',
         source='fnzhan.github.io/files/publications/3DPR.webp',
         description='All 35 frames of the existing animated portrait-relighting preview.'),
    dict(index=1, name='SOGS', image='SOGS-teaser.png',
         source='https://arxiv.org/html/2503.07476v1/SOGS_teaser.png',
         crop_boxes=[(800, 39, 1109, 231), (756, 289, 1120, 479)],
         description='Original SOGS rendered forest and piano-room results, arranged side by side.'),
    dict(index=2, name='VidSeg', local='VidSeg-50.mp4',
         source='https://qianwangx.github.io/VidSeg_diffusion/static/videos/50_9mZFBNGzmok.mp4',
         duration=5.5, description='Synchronized input and final segmentation of the skateboarding demonstration.'),
    dict(index=3, name='Visual-Acoustic-Fields', personal='VAF.mp4', start=0, span=6, duration=6,
         source='fnzhan.github.io/files/publications/VAF.mp4',
         description='Six seconds of the original kitchen visual-acoustic interaction demonstration.'),
]


def build(spec):
    name = spec['name']
    if 'image' in spec:
        source = common.download(spec['image'], spec['source'])
        image = Image.open(source).convert('RGB')
        # Both crops are from the SOGS rendered-image column, not the baseline
        # or gradient maps. Reframe the scenes into a shorter horizontal figure.
        image = common.paired_preview(image, spec['crop_boxes'])
        output = OUT / (name + '-landscape.webp')
        image.save(output, quality=94)
        return {**spec, 'kind': 'image', 'file': output.name,
                'width': image.width, 'height': image.height}

    if name == 'VidSeg':
        source = common.download(spec['local'], spec['source'])
        output = OUT / (name + '.mp4')
        filters = []
        for i, (x, label) in enumerate([(186, 'Input'), (2742, 'Segmentation')]):
            filters.append(f'[0:v]crop=480:480:{x}:0,scale=320:320,setpts=PTS-STARTPTS,fps=30,setsar=1,'
                           'drawbox=x=0:y=0:w=iw:h=28:color=black@0.5:t=fill,'
                           f"drawtext=fontfile='{common.FONT}':text='{label}':fontsize=18:fontcolor=white:x=(w-tw)/2:y=4[v{i}]")
        filters.append('[v0][v1]hstack=inputs=2[out]')
        common.encode(['-i', str(source)], ';'.join(filters), output, spec['duration'], True)
        poster = OUT / (name + '.jpg')
        common.run(['-ss', '1', '-i', str(output), '-frames:v', '1', '-q:v', '2', str(poster)])
        return {**spec, 'kind': 'video', 'file': output.name, 'poster': poster.name,
                'duration_seconds': common.info(output)[0],
                'selection': 'Center 480x480 of original input (column 1) and final output (column 4).'}

    common.OUT = OUT
    return common.build(spec)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for spec in SPECS:
        record = build(spec)
        records.append(record)
        print(record['name'], record['kind'], record.get('duration_seconds', ''), flush=True)
    (OUT / 'manifest.json').write_text(json.dumps(records, indent=2) + '\n')
