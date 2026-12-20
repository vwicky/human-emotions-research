# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Download the photo-based materials of the course worlds from ambientCG (CC0 licence).

Run once before build_worlds.py: uv run experiment/sim/fetch_textures.py
Each material keeps its 1K maps (colour, OpenGL normal, roughness) and each leaf or grass atlas
its colour and opacity maps in models/course_assets/textures/acg/<id>/<id>_<map>.jpg; the sky
keeps its tone-mapped 4K panorama. The folder is not in git (about 72 MB; a first run downloads
about 190 MB of archives, of which the sky is 38 MB). build_worlds.py adds a few pictures it
composes from these files to the same folder.

Every asset: https://ambientcg.com/a/<id>, licence CC0 1.0 (public domain).
"""
import io
from pathlib import Path
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
OUT = HERE / 'models' / 'course_assets' / 'textures' / 'acg'
URL = 'https://ambientcg.com/get?file={file}'

MATERIALS = {
    'Grass004': 'meadow',
    'Gravel043': 'farm yard',
    'WoodSiding005': 'barn walls',
    'CorrugatedSteel005': 'barn roof and silos',
    'Plaster001': 'farmhouse walls',
    'RoofingTiles012A': 'farmhouse roofs',
    'Ground048': 'ploughed fields',
    'ThatchedRoof001A': 'hay bales',
    'Planks040': 'fences and poles',
    'Grass001': 'pasture, verges and rough patches of the meadow',
    'Grass005': 'young crop fields',
    'Ground037': 'worn grass around the pads and gateways',
    'Ground054': 'field tracks',
    'Ground072': 'stubble fields',
    'Road007': 'country road',
    'Bark014': 'tree trunks',
    'Concrete034': 'tunnel on the route',
}
# cut-out atlases (single leaves and grass blades); build_worlds.py composes foliage textures of them
ATLASES = {
    'LeafSet024': 'leaves of trees, hedges and bushes',
    'Foliage001': 'grass tufts',
    'Foliage003': 'dry grass stalks',
}
SKY = 'DaySkyHDRI065A'      # summer sky with cumulus clouds over a wooded horizon
SKY_SIZE = '4K'
# file names include the material id: Gazebo's renderer caches textures by file name
MAPS = {'Color': 'color', 'NormalGL': 'normal', 'Roughness': 'roughness'}
ATLAS_MAPS = {'Color': 'color', 'Opacity': 'opacity'}


def download(file):
    req = urllib.request.Request(URL.format(file=file), headers={'User-Agent': 'course-sim-builder'})
    return zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req, timeout=180).read()))


def fetch(asset, use, archive, wanted):
    """Keeps the files of an archive whose names end with a key of `wanted` as <asset>_<value>."""
    folder = OUT / asset
    targets = {key: folder / f'{asset}_{name}' for key, name in wanted.items()}
    if all(path.exists() for path in targets.values()):
        return
    print(f'{asset} ({use}) ...', flush=True)
    folder.mkdir(parents=True, exist_ok=True)
    with download(archive) as z:
        for member in z.namelist():
            for key, path in targets.items():
                if member.endswith(key):
                    path.write_bytes(z.read(member))
    missing = [path.name for path in targets.values() if not path.exists()]
    if missing:
        raise SystemExit(f'{asset}: missing {missing}')


def main():
    for asset, use in MATERIALS.items():
        fetch(asset, use, f'{asset}_1K-JPG.zip', {f'_{key}.jpg': f'{name}.jpg' for key, name in MAPS.items()})
    for asset, use in ATLASES.items():
        fetch(asset, use, f'{asset}_1K-JPG.zip', {f'_{key}.jpg': f'{name}.jpg' for key, name in ATLAS_MAPS.items()})
    fetch(SKY, 'sky', f'{SKY}_{SKY_SIZE}.zip', {'_TONEMAPPED.jpg': 'panorama.jpg'})
    print('textures in', OUT)


if __name__ == '__main__':
    main()
