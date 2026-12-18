# Data

The images are not in this repository because of their size. This folder holds the labels.

## Images

All images are of syringes on the capture rig (see `acquisition/`), 48 frames per syringe.

| Folder | Contents | Used for |
|---|---|---|
| `B AND W MARKS (40/43/55/67/167 syringes)` | 30 ml syringes on a white background, 374 runs | black-mark classifier |
| `BAD PRINTING (23/34 syringes)` | 30 ml syringes with faded or smeared graduations | PatchCore test set |
| `BEEN ON THE FLOOR (32 images)` | 30 ml syringes dropped on the floor, damage type not recorded | PatchCore test set |
| `Good Syringes` | 65 defect-free 30 ml syringes | PatchCore memory bank and test set |
| `Test Syringes` | 110 syringes of 5, 10, 20 and 50 ml | cross-size test |

## Labels in `annotations/`

| File | Format | Contents |
|---|---|---|
| `merged_annotations.json` | COCO | 12,526 black-mark boxes on 7,547 frames, drawn in Label Studio. Paths are relative to the image folder. |
| `bad_printing_boxes.json` | Label Studio export | One box per frame on 15 bad-printing frames from 15 syringes, for pixel-level AUROC |
| `cross_size_labels_FILLED.csv` | `;`-separated | Per-syringe labels for the cross-size test: size, black mark, bad printing |

In the black-mark data a frame is positive if it has at least one box. Every other frame counts as
negative, including frames of a marked syringe where the mark faces away from the camera.
