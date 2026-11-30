# Image-Quality-Aware Crack Inspection for ROS 2

A ROS 2 Humble package with three nodes: an image publisher, an image-quality checker, and an ONNX crack detector. It runs on recorded images, without robot hardware.

**Status:** prototype. This is not a complete inspection system.

## Nodes
- `image_publisher`: reads images from a folder and publishes them on `/camera/image_raw`.
- `quality_checker`: measures blur (variance of the Laplacian) and brightness, and publishes `/image_quality` (JSON) and `/recapture_request` (Bool).
- `detector`: runs an ONNX YOLO-style crack detector and publishes `/detections/image` (annotated frame) and `/detections/summary` (JSON).

The recapture flag is published, but it does not yet change the detector or any scanning path.

## Requirements
Ubuntu 22.04, ROS 2 Humble, `python3-opencv`, `ros-humble-cv-bridge`, `onnxruntime`, `numpy<2`.

## Build and run
```
cd ~/ros2_ws/src
git clone <repository-url> crack_inspection
cd ~/ros2_ws
colcon build --packages-select crack_inspection
source install/setup.bash
ros2 launch crack_inspection pipeline.launch.py image_dir:=/path/to/images model_path:=/path/to/model.onnx
```

## Model
The model is not included. The detector expects a single-class YOLO-style ONNX export with output shape (1, 5, 8400) and a 640x640 input. Preprocessing: letterbox, RGB, scale to 0-1. Non-maximum suppression is applied in code.

## Results
Evaluated on 20 images (10 from each of two brick and wall datasets: [dataset names and citations]) with synthetic changes in brightness and blur. The detector was trained on pipe-surface images, so this is a cross-domain smoke test. No ground-truth boxes were used, so "images with at least one detection" is not an accuracy measure: a detection may be in the wrong place.

| Condition | Flagged for recapture | Images with ≥1 detection | Unflagged images with ≥1 detection |
|---|---|---|---|
| Clean | 0% | 75% | 75% |
| Dark (brightness x0.35) | 50% | 45% | 50% |
| Bright (x1.8 + 30) | 55% | 90% | 100% |
| Blurred (Gaussian, sigma 3) | 100% | 55% | n/a (all flagged) |

Median blur score (variance of the Laplacian at 256x256): clean 938, blurred 4.2. Median brightness: clean 131, dark 45, bright 230. Thresholds are untuned defaults: blur below 100, brightness below 40 or above 220. Mean CPU inference time was 77 to 123 ms per image ([CPU model], WSL2), including first-call warm-up.

On this sample the quality check flagged every blurred copy and none of the clean images. Detection rates changed with brightness (higher on brightened images), which suggests the detector responds to contrast, so these numbers should not be read as robustness.


## Limitations
- Recorded images only; no camera driver, robot or tf2 frames.
- No ground-truth boxes were used for these results.
- The quality check does not yet feed back into detection.

## Data and licenses
Test images are not included. Sources: [dataset names, licenses, citations].

## Author
Wafik Uddin Wara, Khulna University of Engineering & Technology (KUET).

## License
Apache-2.0
