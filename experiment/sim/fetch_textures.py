# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Download the photo-based materials of the course worlds from ambientCG (CC0 licence).

Run once before build_worlds.py: uv run experiment/sim/fetch_textures.py
Each material keeps three 1K maps (colour, OpenGL normal, roughness) in
models/course_assets/textures/acg/<id>/<id>_<map>.jpg; the folder is not in git (about 32 MB).
"""
import io
from pathlib import Path
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
OUT = HERE / 'models' / 'course_assets' / 'textures' / 'acg'
URL = 'https://ambientcg.com/get?file={id}_1K-JPG.zip'

MATERIALS = {
    'Grass004': 'meadow',
    'Gravel043': 'farm yard',
    'WoodSiding005': 'barn walls',
    'CorrugatedSteel005': 'barn roof and silos',
    'Plaster001': 'farmhouse walls',
    'RoofingTiles012A': 'farmhouse roofs',
    'Ground048': 'ploughed fields',
    'ThatchedRoof001A': 'stubble fields and hay bales',
    'Planks040': 'fences',
}
# file names include the material id: Gazebo's renderer caches textures by file name
MAPS = {'Color': 'color', 'NormalGL': 'normal', 'Roughness': 'roughness'}


def main():
    for asset, use in MATERIALS.items():
        folder = OUT / asset
        if all((folder / f'{asset}_{name}.jpg').exists() for name in MAPS.values()):
            continue
        print(f'{asset} ({use}) ...', flush=True)
        req = urllib.request.Request(URL.format(id=asset), headers={'User-Agent': 'course-sim-builder'})
        data = urllib.request.urlopen(req, timeout=60).read()
        folder.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for member in z.namelist():
                for key, name in MAPS.items():
                    if member.endswith(f'_{key}.jpg'):
                        (folder / f'{asset}_{name}.jpg').write_bytes(z.read(member))
        missing = [n for n in MAPS.values() if not (folder / f'{asset}_{n}.jpg').exists()]
        if missing:
            raise SystemExit(f'{asset}: missing {missing}')
    print('textures in', OUT)


if __name__ == '__main__':
    main()
