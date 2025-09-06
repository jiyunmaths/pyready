"""XML helpers for Ready reaction-diffusion systems.

This is a Python reimplementation of the original C++ IO_XML module. It
provides VTK based readers and writers for the project's extended
``.vti`` and ``.vtu`` formats. The classes mirror the interface of the
former C++ versions so existing higher level code can be ported to
Python more easily.
"""


from vtkmodules.vtkIOXML import (
    vtkXMLImageDataReader,
    vtkXMLUnstructuredGridReader,
    vtkXMLImageDataWriter,
    vtkXMLUnstructuredGridWriter,
)

class RD_XMLImageReader(vtkXMLImageDataReader):
    """Reader for ``.vti`` files containing Ready metadata."""

    def GetType(self):
        rule = self.GetRDElement().FindNestedElementWithName("rule")
        if not rule:
            raise RuntimeError("rule node not found in file")
        t = rule.GetAttribute("type")
        if t is None:
            raise RuntimeError("type attribute missing in rule node")
        return t

    def GetName(self):
        rule = self.GetRDElement().FindNestedElementWithName("rule")
        if not rule:
            raise RuntimeError("rule node not found in file")
        n = rule.GetAttribute("name")
        if n is None:
            raise RuntimeError("name attribute missing in rule node")
        return n

    def GetRDElement(self):
        self.Update()
        root = self.GetXMLParser().GetRootElement()
        if not root:
            raise RuntimeError("No XML found in file")
        rd = root.FindNestedElementWithName("RD")
        if not rd:
            raise RuntimeError("RD node not found in file")
        return rd

    def ShouldGenerateInitialPatternWhenLoading(self):
        gen = self.GetRDElement().FindNestedElementWithName(
            "initial_pattern_generator"
        )
        if not gen:
            return False
        s = gen.GetAttribute("apply_when_loading")
        return s == "true"


class RD_XMLUnstructuredGridReader(vtkXMLUnstructuredGridReader):
    """Reader for ``.vtu`` files containing Ready metadata."""

    def GetType(self):
        rule = self.GetRDElement().FindNestedElementWithName("rule")
        if not rule:
            raise RuntimeError("rule node not found in file")
        t = rule.GetAttribute("type")
        if t is None:
            raise RuntimeError("type attribute missing in rule node")
        return t

    def GetName(self):
        rule = self.GetRDElement().FindNestedElementWithName("rule")
        if not rule:
            raise RuntimeError("rule node not found in file")
        n = rule.GetAttribute("name")
        if n is None:
            raise RuntimeError("name attribute missing in rule node")
        return n

    def GetRDElement(self):
        self.Update()
        root = self.GetXMLParser().GetRootElement()
        if not root:
            raise RuntimeError("No XML found in file")
        rd = root.FindNestedElementWithName("RD")
        if not rd:
            raise RuntimeError("RD node not found in file")
        return rd

    def ShouldGenerateInitialPatternWhenLoading(self):
        gen = self.GetRDElement().FindNestedElementWithName(
            "initial_pattern_generator"
        )
        if not gen:
            return False
        s = gen.GetAttribute("apply_when_loading")
        return s == "true"


class RD_XMLImageWriter(vtkXMLImageDataWriter):
    """Writer for ``vtkImageData`` objects with Ready metadata."""

    def __init__(self):
        super().__init__()
        self.system = None
        self.render_settings = None
        self.generate_initial_pattern_when_loading = False

    def SetSystem(self, rd_system):
        self.system = rd_system

    def SetRenderSettings(self, settings):
        self.render_settings = settings

    def GenerateInitialPatternWhenLoading(self):
        self.generate_initial_pattern_when_loading = True

    def WritePrimaryElement(self, ostream, indent):
        xml = self.system.GetAsXML(self.generate_initial_pattern_when_loading)
        if self.render_settings is not None:
            xml.AddNestedElement(self.render_settings.GetAsXML())
        xml.PrintXML(ostream, indent)
        return super().WritePrimaryElement(ostream, indent)


class RD_XMLUnstructuredGridWriter(vtkXMLUnstructuredGridWriter):
    """Writer for ``vtkUnstructuredGrid`` objects with Ready metadata."""

    def __init__(self):
        super().__init__()
        self.system = None
        self.render_settings = None
        self.generate_initial_pattern_when_loading = False

    def SetSystem(self, rd_system):
        self.system = rd_system

    def SetRenderSettings(self, settings):
        self.render_settings = settings

    def GenerateInitialPatternWhenLoading(self):
        self.generate_initial_pattern_when_loading = True

    def WritePrimaryElement(self, ostream, indent):
        xml = self.system.GetAsXML(self.generate_initial_pattern_when_loading)
        if self.render_settings is not None:
            xml.AddNestedElement(self.render_settings.GetAsXML())
        xml.PrintXML(ostream, indent)
        return super().WritePrimaryElement(ostream, indent)

