import unittest
from unittest.mock import MagicMock

import preview


class GuiError(Exception):
    pass


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.gui = MagicMock()
        self.gui.WINDOW_NORMAL = 0
        self.gui.WND_PROP_VISIBLE = 4
        self.gui.error = GuiError
        self.gui.getWindowProperty.return_value = 1
        self.gui.waitKey.return_value = 27
        self.driver = MagicMock()
        self.camera = self.driver.IRCam.return_value
        self.frame = object()
        self.camera.__enter__.return_value.read.return_value = (True, self.frame)

    def test_preview_follows_group_and_renders_only_live_frame(self):
        preview.preview(self.gui, self.driver, 1)
        self.driver.IRCam.assert_called_once_with(group=1, format_output="gray")
        self.gui.imshow.assert_called_once_with(preview.TITLE, self.frame)
        self.gui.imwrite.assert_not_called()
        self.gui.destroyWindow.assert_called_once_with(preview.TITLE)
        self.camera.__exit__.assert_called_once_with(None, None, None)

    def test_closed_window_exits_and_releases(self):
        self.gui.waitKey.return_value = -1
        self.gui.getWindowProperty.return_value = 0
        preview.preview(self.gui, self.driver)
        self.driver.IRCam.assert_called_once_with(group=None, format_output="gray")
        self.camera.__exit__.assert_called_once_with(None, None, None)

    def test_timeout_without_frames_still_pumps_gui_and_cleans_up(self):
        self.camera.__enter__.return_value.read.return_value = (False, None)
        self.gui.waitKey.return_value = -1
        with self.assertRaisesRegex(RuntimeError, "No infrared frames"):
            preview.preview(self.gui, self.driver, clock=iter([0, 11]).__next__)
        self.gui.imshow.assert_not_called()
        self.gui.waitKey.assert_called_once()
        self.gui.destroyWindow.assert_called_once()
        self.camera.__exit__.assert_called_once()

    def test_negative_group_is_rejected(self):
        with self.assertRaises(preview.argparse.ArgumentTypeError):
            preview.nonnegative("-1")
