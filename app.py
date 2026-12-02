# ruff: noqa: F821
"""Soil-core microscopy slides built with Pixeltable.

`Slides` holds one image per slide with a texture label (clay, silt or sand); computed columns give an
integer label, a grain-contrast score and a resized copy. `Tiles` is an iterator view with one row per
64x64 tile of each slide and stays current as slides are added or deleted.

`pipeline.py` imports a Hugging Face dataset and exports the tiles to a PyTorch DataLoader; there is no
HTTP router.

    pxt schema update app.py soil
    python pipeline.py
"""

import pixeltable as pxt
from pixeltable.functions.image import tile_iterator
from udfs import contrast, flaky_focus, label_id

TableModel = pxt.model_base()


class Slides(TableModel, name='slides'):
    slide_id = pxt.Column(type=pxt.Int, primary_key=True)
    image: pxt.Image
    texture: pxt.String
    core_site: pxt.String
    label = label_id(texture)
    grain_contrast = contrast(image)
    resized = image.resize((128, 128))


class Tiles(
    TableModel,
    name='tiles',
    base=Slides,
    iterator=tile_iterator(Slides.image, tile_size=(64, 64)),
):
    tile_small = tile.resize((32, 32))
    tile_contrast = contrast(tile)
