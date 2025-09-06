"""Top level window for the wxPython GUI.

The original application uses a large C++ class called ``MyFrame`` to manage
menus, toolbars and the 3‑D VTK viewport.  Re‑implementing every feature in
Python would be a sizable task, so this module provides a much smaller
:class:`ReadyFrame` that can be expanded gradually.  The frame currently hosts
a :class:`wx.Notebook` with placeholder panels for the sections that exist in
the C++ version (Patterns, Info and Help).
"""

from __future__ import annotations

import wx

from .panels import HelpPanel, InfoPanel, PatternsPanel


class ReadyFrame(wx.Frame):
    """Main window containing a notebook with a few placeholder panels."""

    def __init__(self, parent: wx.Window | None, title: str = "Ready") -> None:
        super().__init__(parent, title=title, size=(1024, 768))
        self._create_ui()

    # ------------------------------------------------------------------
    def _create_ui(self) -> None:
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        notebook = wx.Notebook(panel)
        self.patterns_panel = PatternsPanel(notebook)
        self.info_panel = InfoPanel(notebook)
        self.help_panel = HelpPanel(notebook)

        notebook.AddPage(self.patterns_panel, "Patterns")
        notebook.AddPage(self.info_panel, "Info")
        notebook.AddPage(self.help_panel, "Help")

        vbox.Add(notebook, 1, wx.EXPAND)
        panel.SetSizer(vbox)

        self.notebook = notebook