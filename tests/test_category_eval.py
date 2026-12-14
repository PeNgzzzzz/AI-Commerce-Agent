from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from eval import build_category_edits as build
from eval.build_unseen import pixel_digest


class PhotoSelectionTests(unittest.TestCase):
    def test_id_and_decoded_pixels_exclude_index_training_and_prior_photos(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            images = folder / "images"
            images.mkdir()
            # Distinct files containing the same decoded pixels as index / training / prior.
            for i, color in enumerate([10, 30, 60, 10, 30, 60, 100, 130, 130]):
                Image.new("RGB", (4, 4), (color, color, color)).save(images / f"{i}.jpg")
            (folder / "styles.csv").write_text(
                "id,articleType,baseColour\n" + "".join(f"{n},Hats,Red\n" for n in range(9)),
                encoding="utf-8",
            )
            catalog = [
                {
                    "id": "0",
                    "image_path": "images/0.jpg",
                    "price": 45,
                    "color": "Blue",
                    "subcategory": "hats",
                }
            ]

            def ref(i):
                return {"external_image_id": str(i), "pixels_sha256": pixel_digest(images / f"{i}.jpg")}

            with (
                patch.object(
                    build, "load_queries", side_effect=lambda path: [ref(1)] if path == build.UNSEEN else []
                ),
                patch.object(build, "training_photos", return_value=[ref(2)]),
                patch.object(build, "split_subcategories", return_value={"hats"}),
            ):
                rows = list(build.generate(catalog, folder))
                self.assertEqual(rows, list(build.generate(catalog, folder)))
            self.assertEqual(len(rows), 2)
            self.assertEqual(
                {r["pixels_sha256"] for r in rows}, {ref(6)["pixels_sha256"], ref(7)["pixels_sha256"]}
            )
            self.assertTrue(all(q["split"] == "test" for q in rows))
            self.assertEqual(rows[0]["constraints"], {"subcategory": "hats", "color": "Blue"})
            self.assertEqual(rows[1]["constraints"], {"subcategory": "hats", "max_price": 45})
