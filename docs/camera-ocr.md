# InSight camera reader

The camera reader uses OpenCV to capture a frame and EasyOCR’s pretrained PyTorch models to locate and read printed English letters, words, and numbers. Use signs with clear lettering, such as room numbers, labels, or classroom notices. The reader reports text and a model confidence score for each detected region. It processes frames locally in memory and captures only when requested.

## Set up

Use Python 3.12 in a fresh virtual environment. The Windows PowerShell commands below install CPU wheels. For another platform, check the [PyTorch installation guide](https://pytorch.org/get-started/locally/).

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install "torch>=2.6,<3" torchvision --index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python -m pip install -r requirements-ocr.txt
.venv\Scripts\python camera_ocr.py --download-models
```

The last command explicitly downloads the English detection and recognition weights from [EasyOCR](https://github.com/JaidedAI/EasyOCR). Use `--model-dir` on both download and read commands to choose a different cache directory. Reading with weights already installed does not request a download.

## Read a sign

```powershell
.venv\Scripts\python camera_ocr.py --image printed-sign.png
.venv\Scripts\python camera_ocr.py --video recorded-sign.avi
.venv\Scripts\python camera_ocr.py --camera 0
```

Image mode reads a saved picture. Video mode reads the first frame. Camera mode waits for Enter. Type `q` to release the camera and exit. On the Windows test machine, camera 0 returned a frame with `--backend dshow`. If the camera fails to open, close competing camera apps or try camera index 1. Move the sign closer if letters look small. Raise `--min-confidence` to suppress more uncertain text. These scores are model outputs, not calibrated probabilities.

The terminal shows the text. Speech, live framing guidance, and recognition of symbols or objects need their own tests and design work. Keep this prototype to controlled reading tasks. Street crossing, navigation and the interpretation of traffic controls are outside its scope.

## Checks

Run `python -m unittest discover -s tests -p "test_camera_ocr.py"`. The unit tests cover confidence filtering, source selection, failed reads, and camera cleanup. For a real integration check, use a saved image and video with known text, then repeat with the intended USB webcam.
