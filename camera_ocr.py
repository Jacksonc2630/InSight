"""Read printed English text from a local image, video frame, or webcam."""
import argparse
from contextlib import contextmanager
import math
import os
from pathlib import Path
import sys


def read_text(reader, frame, minimum):
    """Return recognized text and model confidence for each detected region."""
    hits = []
    for _, value, confidence in reader.readtext(frame, detail=1, paragraph=False):
        text = value.strip()
        if text and math.isfinite(confidence) and confidence >= minimum:
            hits.append((text, float(confidence)))
    return hits


def display(hits, emit=print):
    if not hits:
        emit("No confident text found. Try more light, bigger print, or a steadier view.")
    for text, confidence in hits:
        emit(f"{confidence:.2f}  {text}")


@contextmanager
def capture(cv, source, api):
    camera = cv.VideoCapture(source, api)
    try:
        if not camera.isOpened():
            raise RuntimeError(f"Could not open capture source {source}. Check the path, camera index, or permissions.")
        yield camera
    finally:
        camera.release()


def read_capture(cv, reader, source, api, minimum, *, live, ask=input, emit=print):
    with capture(cv, source, api) as camera:
        while not live or ask("Press Enter to capture, or type q to quit: ").strip().lower() != "q":
            ok, frame = camera.read()
            if not ok or frame is None:
                raise RuntimeError("Capture opened but did not return a frame.")
            display(read_text(reader, frame, minimum), emit)
            if not live:
                return


def confidence_threshold(raw):
    value = float(raw)
    if not 0 <= value <= 1:
        raise argparse.ArgumentTypeError("confidence must be between 0 and 1")
    return value


def camera_index(raw):
    value = int(raw)
    if value < 0:
        raise argparse.ArgumentTypeError("camera index must be zero or greater")
    return value


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--download-models", action="store_true", help="Download the English OCR model from its upstream release.")
    sources.add_argument("--image", type=Path, help="Read a saved image.")
    sources.add_argument("--video", type=Path, help="Read the first frame of a local video.")
    sources.add_argument("--camera", type=camera_index, help="Capture from a webcam on demand.")
    parser.add_argument("--model-dir", type=Path, default=Path.home() / ".insight" / "ocr")
    parser.add_argument("--min-confidence", type=confidence_threshold, default=0.35)
    parser.add_argument("--backend", choices=("auto", "dshow", "msmf"), default="auto")
    return parser


def main(argv=None):
    parser = make_parser()
    args = parser.parse_args(argv)
    if args.backend != "auto" and args.camera is None:
        parser.error("--backend applies to webcam capture only")
    if args.backend != "auto" and sys.platform != "win32":
        parser.error("dshow and msmf are Windows capture backends")
    for path in (args.image, args.video):
        if path is not None and not path.is_file():
            parser.error(f"local file does not exist: {path}")
    try:
        # Force restricted state-dict loading even when a dependency omits the flag.
        os.environ["TORCH_FORCE_WEIGHTS_ONLY_LOAD"] = "1"
        import cv2
        import easyocr

        reader = easyocr.Reader(
            ["en"], gpu=False, model_storage_directory=str(args.model_dir),
            user_network_directory=str(args.model_dir / "networks"),
            download_enabled=args.download_models, verbose=False,
        )
        if args.download_models:
            print(f"English OCR weights loaded from {args.model_dir}")
        elif args.image is not None:
            # File handles preserve Unicode paths across OpenCV versions on Windows.
            import numpy as np
            encoded = np.fromfile(args.image, dtype=np.uint8)
            frame = cv2.imdecode(encoded, cv2.IMREAD_COLOR) if encoded.size else None
            if frame is None:
                raise RuntimeError(f"Could not decode image: {args.image}")
            display(read_text(reader, frame, args.min_confidence))
        elif args.video is not None:
            read_capture(cv2, reader, str(args.video), cv2.CAP_ANY, args.min_confidence, live=False)
        else:
            api = {"auto": cv2.CAP_ANY, "dshow": cv2.CAP_DSHOW, "msmf": cv2.CAP_MSMF}
            read_capture(cv2, reader, args.camera, api[args.backend], args.min_confidence, live=True)
    except (EOFError, KeyboardInterrupt):
        return 0
    except ImportError as error:
        print(f"InSight: install the OCR dependencies first (see docs/camera-ocr.md). {error}", file=sys.stderr)
        return 1
    except FileNotFoundError as error:
        print(f"InSight: {error}. Run --download-models to install the weights.", file=sys.stderr)
        return 1
    except (OSError, RuntimeError, ValueError) as error:
        print(f"InSight: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
