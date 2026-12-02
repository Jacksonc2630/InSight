import unittest
from unittest.mock import Mock, patch

from camera_ocr import make_parser, read_capture, read_text


class ReaderTests(unittest.TestCase):
    def test_keep_text_and_numbers_with_sufficient_confidence(self):
        reader = Mock()
        reader.readtext.return_value = [
            ([], " ROOM 204 ", 0.9),
            ([], "", 0.99),
            ([], "uncertain", 0.2),
            ([], "bad score", float("nan")),
        ]
        self.assertEqual(read_text(reader, "frame", 0.35), [("ROOM 204", 0.9)])
        reader.readtext.assert_called_once_with("frame", detail=1, paragraph=False)

    def test_video_reads_one_frame_and_releases(self):
        cv, reader = Mock(), Mock()
        camera = cv.VideoCapture.return_value
        camera.read.return_value = (True, "frame")
        reader.readtext.return_value = [([], "A12", 0.8)]
        emit = Mock()
        read_capture(cv, reader, "example.avi", 0, 0.35, live=False, emit=emit)
        camera.read.assert_called_once()
        camera.release.assert_called_once()
        emit.assert_called_once_with("0.80  A12")

    def test_camera_reads_only_when_requested(self):
        cv, reader = Mock(), Mock()
        camera = cv.VideoCapture.return_value
        camera.read.return_value = (True, "frame")
        reader.readtext.return_value = []
        read_capture(cv, reader, 0, 0, 0.35, live=True, ask=Mock(side_effect=["", "q"]), emit=Mock())
        camera.read.assert_called_once()
        camera.release.assert_called_once()

    def test_errors_release_camera(self):
        for opened in (False, True):
            with self.subTest(opened=opened):
                cv = Mock()
                camera = cv.VideoCapture.return_value
                camera.isOpened.return_value = opened
                camera.read.return_value = (False, None)
                with self.assertRaises(RuntimeError):
                    read_capture(cv, Mock(), 0, 0, 0.35, live=False, emit=Mock())
                camera.release.assert_called_once()

    def test_bad_arguments(self):
        for args in ([], ["--camera", "-1"], ["--camera", "0", "--image", "sign.png"],
                     ["--camera", "0", "--min-confidence", "NaN"]):
            with self.subTest(args=args), patch("sys.stderr"), self.assertRaises(SystemExit):
                make_parser().parse_args(args)


if __name__ == "__main__":
    unittest.main()
