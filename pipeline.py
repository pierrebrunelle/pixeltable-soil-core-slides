"""Batch ETL: import a Hugging Face dataset of soil-core slides, add tiles, and export to PyTorch.

Run after `pxt schema update app.py soil`:

    python pipeline.py            # build the dataset, import it, export training batches
"""

import random
from pathlib import Path

import datasets
import PIL.Image
import PIL.ImageDraw
import torch
from app import Slides, Tiles
from torch.utils.data import DataLoader

import pixeltable as pxt

DATA = Path(__file__).parent / 'data'
SITES = ('ridge-a', 'ridge-b', 'delta-c')
GRAIN = {'clay': (1, 3), 'silt': (3, 6), 'sand': (7, 12)}  # dot radius range per texture


def make_slide(texture: str, seed: int) -> PIL.Image.Image:
    """Draw a 128x128 synthetic thin-section: random mineral grains whose size depends on the texture."""
    rng = random.Random(seed)
    img = PIL.Image.new('RGB', (128, 128), (205, 190, 170))
    draw = PIL.ImageDraw.Draw(img)
    lo, hi = GRAIN[texture]
    for _ in range(int(2400 / (hi * hi))):
        x, y, r = rng.randrange(128), rng.randrange(128), rng.randint(lo, hi)
        shade = rng.randint(40, 200)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(shade, shade - 10, shade - 30))
    return img


def build_hf_dataset(n_per_class: int = 8) -> datasets.Dataset:
    DATA.mkdir(exist_ok=True)
    rows: dict[str, list] = {'slide_id': [], 'image': [], 'texture': [], 'core_site': []}
    sid = 1
    for texture in GRAIN:
        for k in range(n_per_class):
            path = DATA / f'slide_{sid:03d}.png'
            make_slide(texture, seed=sid).save(path)
            rows['slide_id'].append(sid)
            rows['image'].append({'bytes': path.read_bytes(), 'path': path.name})
            rows['texture'].append(texture)
            rows['core_site'].append(SITES[k % len(SITES)])
            sid += 1
    return datasets.Dataset.from_dict(rows).cast_column('image', datasets.Image())


def main() -> None:
    Slides.bind_all('soil')

    # 1. Import the Hugging Face dataset into a staging table, then load it into the app's tables.
    # The image bytes are embedded in the dataset (a path-only Image entry imports as NULL).
    ds = build_hf_dataset()
    pxt.drop_table('soil/hf_stage', if_not_exists='ignore')
    pxt.get_table('soil/slides').delete()  # rerunnable: start from empty slides (tiles follow)
    stage = pxt.create_table('soil/hf_stage', source=ds)
    print('staged columns:', stage.columns())
    # Insert row dicts: inserting a Query leaves the target's computed columns NULL on pxt 0.7.26.
    rows = stage.select(stage.slide_id, stage.image, stage.texture, stage.core_site).collect()
    status = Slides.insert(list(rows))
    print('slides inserted:', status.row_count_stats.inserted_rows, 'total incl. tiles:', status.num_rows)

    # 2. Stratified sample: 3 slides of each texture for a validation split.
    slides = pxt.get_table('soil/slides')
    val = slides.select(slides.slide_id, slides.texture).sample(n_per_stratum=3, stratify_by=slides.texture, seed=0).collect()
    print('validation sample:', sorted(val['slide_id']))

    # 3. Export tiles as a PyTorch dataset and read one batch.
    tiles = pxt.get_table('soil/tiles')
    train = tiles.select(tiles.tile_small, tiles.label).to_pytorch_dataset(image_format='pt')
    batch = next(iter(DataLoader(train, batch_size=16)))
    print('batch tile_small:', tuple(batch['tile_small'].shape), batch['tile_small'].dtype, 'label:', batch['label'][:8].tolist())
    assert isinstance(batch['label'], torch.Tensor)


if __name__ == '__main__':
    main()
