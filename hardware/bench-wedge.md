# InSight webcam bench wedge

I want to test printed signs at a repeatable angle before putting a camera on glasses. This wedge holds an enclosed webcam with a flat base for a seated, indoor test. It tilts the base 12° down toward a sign on the desk.

[Download the default STL](bench-wedge.stl) · [View the model generator](bench_wedge.py)

| Dimension | Default |
| --- | ---: |
| Footprint | 72 × 68 mm |
| Depth available behind the lip, measured along the desk | 64 mm |
| Seating surface angle | 12° |
| Front stop height above the seating surface | 4 mm |
| Highest point at the rear | 19.45 mm |

## Fit and print

1. Measure the webcam’s enclosed base. It should sit fully on the seating surface with room for its plug. Check that the front lip contacts the base below the camera housing and leaves the lens clear. This holder is intended for an enclosed webcam with a flat base.
2. Import the STL at 100% in millimeters. Set the flat underside on the build plate. Preview the geometry in the slicer before printing.
3. With the stand on a low, stable table, add a removable grippy pad or mounting tape between the stand and camera if it shifts. Leave slack in the USB cable and anchor it to the desk so a tug cannot pull the camera forward. Unplug before adjusting the setup. Bench use only.

### Resize the wedge

From the repository root, run this to generate a 10° version for a different webcam footprint.

```sh
python hardware/bench_wedge.py webcam-fit.stl --width 80 --depth 75 --angle 10
```

The tests verify mesh geometry. The model has yet to be printed or fitted to a physical camera.

## Use it for an OCR check

Open the [camera reader instructions](../docs/camera-ocr.md). Record the wedge angle, distance from the lens to the sign, lighting, expected text, and OCR result. Change one setup variable at a time. Keep room numbers, letters, and multiword signs in the test set.
