# Automated visual inspection of syringes

A camera rig and two computer vision models that look for defects on 30 ml syringes:

- **Black marks:** an EfficientNet-B2 classifier, fine-tuned on frames labelled in Label Studio.
- **Bad printing** (faded or smeared graduations): PatchCore anomaly detection, which learns only
  from defect-free syringes and so needs no defect labels.

A syringe is rejected if either model flags any of its frames. This was my MSc Machine Learning
dissertation at the University of Nottingham (2026).

![PatchCore heatmaps on four bad-printing syringes and two good ones](results/figures/patchcore_heatmaps.png)
_PatchCore anomaly maps. The first four syringes have printing defects and the hottest region sits on
the defect. The last two are defect-free._

## Pipeline

1. **Capture:** each syringe is turned through 360° in 48 steps and photographed at each step.
2. **Black marks:** every frame is scored by the classifier.
3. **Bad printing:** the 16 frames where the printed scale faces the camera are scored by PatchCore.
4. **Decision:** each model takes the highest score over its frames, and the syringe is rejected if
   either score is above that model's threshold.

Splits are made by syringe, never by frame, so frames of the same syringe never appear in both
training and test data.

## Results

### Black marks (30 ml, frame level)

374 syringes (17,952 frames) split 70/15/15 by syringe. Test set: 58 syringes, 2,784 frames.

| Metric                    | Value |
| ------------------------- | ----- |
| AUROC                     | 0.937 |
| Accuracy (threshold 0.5)  | 89.0% |
| Recall (threshold 0.5)    | 89.5% |
| Precision (threshold 0.5) | 86.8% |

Figures: [loss curve](results/figures/black_mark_loss_curve.pdf),
[accuracy curve](results/figures/black_mark_accuracy_curve.pdf),
[confusion matrix](results/figures/black_mark_confusion_matrix.pdf).

_The confusion matrix is at threshold 0.5. Validation loss
stops improving after about epoch 12 while training loss keeps falling, so early stopping kept the
epoch 12 checkpoint. These figures come from a run on 30 August with the same settings. GPU training
is not fully deterministic, so the notebook's final run differs slightly: its confusion matrix has
1341 and 173 in the top row instead of 1340 and 174. The metrics in the table are from the
notebook run._

### Bad printing (30 ml)

Memory bank built from 30 good syringes. Test set: 35 other good syringes and 88 defective ones.

| Metric                                          | Value                  |
| ----------------------------------------------- | ---------------------- |
| Frame-level AUROC (1,968 frames)                | 1.000                  |
| Syringe-level AUROC (123 syringes)              | 1.000                  |
| Good syringes flagged, leave-one-out            | 1 of 35                |
| Pixel-level AUROC on 15 labelled frames, pooled | 0.923                  |
| Pixel-level AUROC, mean per frame (range)       | 0.877 (0.762 to 0.973) |

![Score distributions for good and bad-printing frames and syringes](results/figures/patchcore_score_distributions.png)

### Other syringe sizes (5, 10, 20, 50 ml)

Both 30 ml models applied unchanged to 110 syringes of other sizes, 47 of them defective.

|                   | Defective syringes caught | Good syringes rejected |
| ----------------- | ------------------------- | ---------------------- |
| Combined pipeline | 47 of 47                  | 63 of 63               |

**The pipeline does not transfer to other sizes.** It rejects every syringe. The black-mark scores
still rank defective syringes higher on average (0.87 vs 0.66), but the bad-printing scores do not
(3.02 vs 3.08): PatchCore treats any syringe that doesn't look like a 30 ml one as anomalous.

## Repository layout

```
acquisition/   capture rig scripts (camera, stepper motor, DAQ)
notebooks/
  01_black_mark_classifier     train and evaluate EfficientNet-B2
  02_patchcore_bad_printing    build the memory bank, score, heatmaps, pixel AUROC
  03_cross_size_evaluation     both models on 5 to 50 ml syringes
data/          labels and a description of the image folders
models/        trained black-mark weights (EfficientNet-B2, 31 MB)
results/       saved figures
```

The notebooks are saved with their outputs, so the results can be read without running anything.

## Running the notebooks

They were run on Google Colab with a T4 GPU and expect this layout in Google Drive:

```
MyDrive/Quality Control Syringes/
  syringe_images_[B and W]_and_[BAD PRINTING].zip
  Good Syringes.zip
  Test Syringes.zip
  merged_annotations.json
  efficientnet_b2_results/black_mark_efficientnet_b2_best.pth   (notebook 03)
```

Notebooks 02 and 03 also read their label files from `/content/`, so upload them to the Colab session
first. Install the dependencies with `pip install -r requirements.txt`. The image archives are needed
to rerun anything; see [`data/README.md`](data/README.md).

## Credits

Kamille Kowo, MSc Machine Learning, School of Physics and Astronomy, University of Nottingham.
`acquisition/y2daq.py` comes from the School's year 2 laboratory.
