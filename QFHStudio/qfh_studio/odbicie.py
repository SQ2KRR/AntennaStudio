"""Jednakowe zachowanie odbicia również w FreeCAD 1.0 z OCCT 7.8."""
import FreeCAD as App
import Part

def odbij_x(bryla):
    # W niektórych wydaniach mirror pomija położenie bryły na najwyższym
    # poziomie. Neutralny kontener przenosi transformację na poziom dziecka.
    if bryla.Placement.isIdentity():
        return bryla.mirror(App.Vector(), App.Vector(1, 0, 0))
    zbior = Part.Compound([bryla])
    return zbior.mirror(App.Vector(), App.Vector(1, 0, 0)).childShapes()[0]
