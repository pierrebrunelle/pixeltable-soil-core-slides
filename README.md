<!-- pixeltable-example-app: 20261202-soil-core-slides -->
# Export a multimodal table to a PyTorch dataset for training in Python

Keep the images, labels and derived columns in a Pixeltable table, then call select(image_col, label_col).to_pytorch_dataset(image_format='pt') on a query. The result is an iterable dataset for torch.utils.data.DataLoader; tiles, resizes and labels are computed columns, so new slides flow into the export without a rewrite of the folder layout. Install torch and torchvision first.

**Replaces:** ad-hoc folder layouts + a Hugging Face dataset script

![soil-core microscopy slides pipeline built with Pixeltable](.github/social-preview.png)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-soil-core-slides?quickstart=1)
[![Built with Pixeltable](https://img.shields.io/badge/built%20with-Pixeltable-5b4bff)](https://pixeltable.com)
[![PyPI - pixeltable](https://img.shields.io/pypi/v/pixeltable?label=pixeltable)](https://pypi.org/project/pixeltable/)
[![GitHub stars](https://img.shields.io/github/stars/pixeltable/pixeltable?style=social)](https://github.com/pixeltable/pixeltable)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

A lab scans soil-core thin sections and labels each slide clay, silt or sand. pipeline.py builds a small Hugging Face dataset (image bytes plus labels), imports it into a staging table with create_table(source=dataset), and loads it into slides, where computed columns turn the texture name into an integer label, measure grain contrast with a UDF and resize the image. tiles is an iterator view (tile_iterator, 64x64) with a 32x32 tile column and per-tile contrast, kept current as slides are added or deleted. A stratified query (sample(n_per_stratum=3, stratify_by=texture)) picks a validation split, and tiles.select(tile_small, label).to_pytorch_dataset(image_format='pt') feeds a torch DataLoader. No LLM or API key is needed.

[Pixeltable](https://pixeltable.com) is open-source, Python-native **multimodal AI data infrastructure**: tables, incremental computed columns, UDFs, indexes and serving in one library, running locally or on Pixeltable Cloud.

> ⭐ **Like this example?** Star [pixeltable/pixeltable](https://github.com/pixeltable/pixeltable) on GitHub. It helps other developers find it.

## What this example shows

- **Incremental computed columns** powered by plain Python UDFs (`@pxt.udf`)
- **Multimodal media columns** with configurable media destinations
- **Importable UDF module**: UDFs live in `udfs.py`; tables and queries live in `app.py` (Pixeltable resolves UDFs by module path)
- **`pixeltable.toml`** declares a local database and a **Pixeltable Cloud** database, so the same code deploys with `pxt db update`



## What's inside

| File | What it is |
|------|------------|
| `.devcontainer/devcontainer.json` | GitHub Codespaces / Dev Container config: Python 3.12, installs `requirements.txt` |
| `.github/social-preview.png` | Social preview image (1280x640) |
| `CITATION.cff` | Citation metadata (authors, license, release date, keywords) |
| `app.py` | Tables declared as Python classes and `@pxt.query` functions |
| `data/slide_001.png` | Sample data |
| `data/slide_002.png` | Sample data |
| `data/slide_003.png` | Sample data |
| `data/slide_004.png` | Sample data |
| `data/slide_005.png` | Sample data |
| `data/slide_006.png` | Sample data |
| `data/slide_007.png` | Sample data |
| `data/slide_008.png` | Sample data |
| `data/slide_009.png` | Sample data |
| `data/slide_010.png` | Sample data |
| `data/slide_011.png` | Sample data |
| `data/slide_012.png` | Sample data |
| `data/slide_013.png` | Sample data |
| `data/slide_014.png` | Sample data |
| `data/slide_015.png` | Sample data |
| `data/slide_016.png` | Sample data |
| `data/slide_017.png` | Sample data |
| `data/slide_018.png` | Sample data |
| `data/slide_019.png` | Sample data |
| `data/slide_020.png` | Sample data |
| `data/slide_021.png` | Sample data |
| `data/slide_022.png` | Sample data |
| `data/slide_023.png` | Sample data |
| `data/slide_024.png` | Sample data |
| `pipeline.py` | Batch ETL: import a Hugging Face dataset of soil-core slides, add tiles, and export to PyTorch |
| `pixeltable.toml` | Project config: the local database plus a Pixeltable Cloud database (sizing, deploy excludes) |
| `udfs.py` | Pixeltable UDFs (`@pxt.udf`) in their own importable module, imported by `app.py` |
| `requirements.txt` / `pyproject.toml` | Dependencies (`pixeltable>=0.7.26`) |

**Tables**

| Table | Stored columns | Computed columns |
|-------|---------|------------------|
| `slides` | `slide_id`, `image`, `texture`, `core_site` | `label`, `grain_contrast`, `resized` |
| `tiles` | - | `tile_small`, `tile_contrast` |

## Run in your browser (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-soil-core-slides?quickstart=1)

1. Click **Open in GitHub Codespaces** above (or [this link](https://codespaces.new/pierrebrunelle/pixeltable-soil-core-slides?quickstart=1)). The dev container installs Python 3.12 and `pixeltable>=0.7.26` from `requirements.txt`.
2. In the codespace terminal, create the tables, seed them and run the app:

   ```bash
   pxt schema update app.py soil
   pxt schema update app.py soil                # slides table + tiles iterator view
   python pipeline.py                           # build the dataset, import it, tile, sample, export one batch
   ```


## Quickstart

Requires Python 3.11+ and `pixeltable>=0.7.26`.

```bash
git clone https://github.com/pierrebrunelle/pixeltable-soil-core-slides.git
cd pixeltable-soil-core-slides
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Create the tables in a local catalog directory named `soil`
pxt schema update app.py soil

pxt schema update app.py soil                # slides table + tiles iterator view
python pipeline.py                           # build the dataset, import it, tile, sample, export one batch
```

## Deploy to Pixeltable Cloud

The same `app.py` runs on [Pixeltable Cloud](https://pixeltable.com). Sign in (or get a free trial database with `pxt new`), point the second database entry in `pixeltable.toml` at your own database, then deploy:

```bash
pxt login                       # or: export PIXELTABLE_API_KEY=<your-api-key>
# edit pixeltable.toml: name = 'pxt://<your-org>:<your-db>'
pxt db update pxt://<your-org>:<your-db>                 # build the image and upload the project
pxt schema update app.py pxt://<your-org>:<your-db>       # create the tables at the database root (no per-app folder)
```

Keep keys in environment variables or `pxt secret set`, never in code.

## Code walkthrough

**1. Business logic is plain Python, in `udfs.py`.** A `@pxt.udf` function can be used as a column expression. Pixeltable records UDFs by module path (`udfs.label_id`), so they live in their own importable module rather than inline in the app: the daemon, serving workers and Pixeltable Cloud import it again by that path.

```python
# udfs.py
@pxt.udf
def label_id(name: str) -> int:
    """Integer class id for a texture name; raises on an unknown name."""
    return CLASSES.index(name)
```

**2. Tables are Python classes (`app.py`).** Annotated attributes are stored columns; attributes assigned an expression are **computed columns** (`label`, `grain_contrast`, `resized`), evaluated incrementally on every insert or update and recomputed when their inputs change.

```python
# app.py
class Slides(TableModel, name='slides'):
    slide_id = pxt.Column(type=pxt.Int, primary_key=True)
    image: pxt.Image
    texture: pxt.String
    core_site: pxt.String
    label = label_id(texture)
    grain_contrast = contrast(image)
    resized = image.resize((128, 128))
```

## FAQ

**How do I import a Hugging Face dataset with images?**

Pass the datasets.Dataset to pxt.create_table(path, source=dataset). Embed the image bytes in the dataset ({'bytes': ..., 'path': ...}): an Image entry that carries only a file path imports as NULL.

**Why does to_pytorch_dataset ask for torchvision?**

The export needs both torch and torchvision; install them with pip install torch torchvision before calling it.

**How do I get a stratified validation split?**

Use query.sample(n_per_stratum=3, stratify_by=table.texture, seed=0).collect(). A view accepts only an unstratified fraction, so per-class samples are a query.

**What happens to rows whose computed column failed?**

The cell keeps its error. Find them with where(col.errortype != None) and rerun only those cells with recompute_columns(col, errors_only=True).

## Learn more

- 🌐 Website: https://pixeltable.com
- 📚 Docs: https://docs.pixeltable.com
- 💻 Source: https://github.com/pixeltable/pixeltable (⭐ star it if Pixeltable is useful to you)
- 📦 PyPI: https://pypi.org/project/pixeltable/
- 🧩 More example apps: https://pierrebrunelle.github.io/awesome-pixeltable-apps/

**[More Pixeltable example apps →](https://pierrebrunelle.github.io/awesome-pixeltable-apps/)**

---

<sub>Built as part of a daily series of Pixeltable example apps · Pixeltable 0.7.26 · Python, incremental computed columns · Licensed under Apache-2.0.</sub>
