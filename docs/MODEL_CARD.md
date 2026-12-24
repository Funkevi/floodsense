# FloodSense model status

Version 0.1.2 is an annotation inspection and measurement pilot. No trainable model, imported checkpoint, inference, calibration or probability raster is present. All measurements are derived from supplied vectors. There is no performance estimate.

Before training, verify observation chronology and landmark alignment, review centreline widths, obtain independent scenes and seal spatial splits. Check class-specific validity and leakage before fitting a randomly initialized optical baseline. Radar, damage, depth and access modeling require separate evidence. The current case cannot support claims about those tasks.

## 2026-12-22 source-only update

The CLI now supports .\scripts\run.ps1 research. Run 087bfd8e79e94ff19b86b6a9af03802d used only pre-event RGB values divided by 255. The original NumPy network has three inputs, eight tanh units and one building logit. Seed 37, random weights, zero biases, 120 full-batch gradient descent steps at 0.5, balanced binary cross-entropy. One pixel centre every five rows and columns yielded 67,600 training observations including 4,615 mapped building positives. Training loss decreased from 0.692955 to 0.670377. The next update agreed exactly after reloading the private checkpoint. No test data or held-out accuracy. This is a training implementation check only. It cannot predict flood status or establish generalization. The packaged viewer still uses labels exclusively.
