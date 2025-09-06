"""These simple panel classes serve as stand‑ins for the much more fully featured
C++ panels found in the original project.  They mainly provide a labelled
static text so that the user can see which panel they are viewing.
"""

from __future__ import annotations

import wx


class LabeledPanel(wx.Panel):
    """Base class that shows a label centred in the panel."""

    def __init__(self, parent: wx.Window, label: str) -> None:
        super().__init__(parent)
        text = wx.StaticText(self, label=label)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.AddStretchSpacer()
        sizer.Add(text, 0, wx.ALIGN_CENTER)
        sizer.AddStretchSpacer()
        self.SetSizer(sizer)


class PatternsPanel(LabeledPanel):
    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent, "Patterns browser goes here")


class InfoPanel(LabeledPanel):
    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent, "Info view goes here")


class HelpPanel(LabeledPanel):
    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent, "Help content goes here")