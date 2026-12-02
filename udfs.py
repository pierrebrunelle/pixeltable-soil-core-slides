"""UDFs for the soil-core slide training-export pipeline (pure Python, no table imports)."""

import PIL.Image
import PIL.ImageStat

import pixeltable as pxt

# Texture classes, in the order used for integer labels.
CLASSES = ('clay', 'silt', 'sand')


@pxt.udf
def label_id(name: str) -> int:
    """Integer class id for a texture name; raises on an unknown name."""
    return CLASSES.index(name)


@pxt.udf
def contrast(img: PIL.Image.Image) -> float:
    """Standard deviation of grayscale intensity: a cheap texture signal."""
    return float(PIL.ImageStat.Stat(img.convert('L')).stddev[0])


@pxt.udf
def flaky_focus(img: PIL.Image.Image, slide_id: int) -> float:
    """Sharpness proxy that fails on every 7th slide, to exercise failed-cell recovery."""
    if slide_id % 7 == 0:
        raise ValueError(f'focus sensor offline for slide {slide_id}')
    return float(PIL.ImageStat.Stat(img.convert('L').resize((16, 16))).var[0])
