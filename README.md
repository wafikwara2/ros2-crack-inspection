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
Evaluated on [N] images from [dataset names and citations], covering brick and wall surfaces. The detector was trained on pipe-surface images, so this is a cross-domain check and not a measure of accuracy.

| Condition | Images flagged for recapture | Images with at least one detection |
|---|---|---|
| Clean | [ ]% | [ ]% |
| Dark | [ ]% | [ ]% |
| Bright | [ ]% | [ ]% |
| Blurred | [ ]% | [ ]% |

Mean CPU inference time: [ ] ms per image ([CPU model], WSL2). Quality thresholds were set by inspecting the measured blur and brightness values on these images.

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
