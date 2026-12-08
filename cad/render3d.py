"""Render a cadquery Assembly to PNG with VTK (off-screen, z-buffer, smooth lighting)."""
import numpy as np, vtk

def _poly(shp, tol):
    v, f = shp.tessellate(tol, 0.3)
    pts = vtk.vtkPoints()
    for p in v: pts.InsertNextPoint(p.x, p.y, p.z)
    cells = vtk.vtkCellArray()
    for t in f:
        cells.InsertNextCell(3); [cells.InsertCellPoint(int(i)) for i in t]
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(35); n.SplittingOn(); n.Update()
    return n.GetOutput()

def render(asm, path, elev=25, azim=-60, size=(1800, 1200), tol=5.0, skip=(), zoom=1.0, focal=None, bg=(1, 1, 1)):
    ren = vtk.vtkRenderer(); ren.SetBackground(*bg)
    bounds = None
    for c in asm.children:
        if any(s in c.name for s in skip): continue
        shp = c.obj.val() if hasattr(c.obj, "val") else c.obj
        pd = _poly(shp, tol)
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        a = vtk.vtkActor(); a.SetMapper(m)
        col = c.color.toTuple()[:3] if c.color else (0.7, 0.7, 0.7)
        a.GetProperty().SetColor(*col); a.GetProperty().SetSpecular(0.15); a.GetProperty().SetAmbient(0.25)
        if c.color and c.color.toTuple()[3] < 1: a.GetProperty().SetOpacity(c.color.toTuple()[3])
        ren.AddActor(a)
    ren.ResetCamera(); b = ren.ComputeVisiblePropBounds()
    cx, cy, cz = [(b[2*i]+b[2*i+1])/2 for i in range(3)]
    if focal: cx, cy, cz = focal
    r = max(b[1]-b[0], b[3]-b[2], b[5]-b[4])
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(cx, cy, cz); cam.SetViewUp(0, 0, 1)
    e, a_ = np.radians(elev), np.radians(azim); d = r*1.9/zoom
    cam.SetPosition(cx+d*np.cos(e)*np.cos(a_), cy+d*np.cos(e)*np.sin(a_), cz+d*np.sin(e))
    cam.SetViewAngle(30); ren.ResetCameraClippingRange()
    ren.SetUseDepthPeeling(0)
    L = vtk.vtkLight(); L.SetLightTypeToCameraLight(); L.SetPosition(-1, 1, 2); L.SetIntensity(0.9); ren.AddLight(L)
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.AddRenderer(ren); rw.SetMultiSamples(4)
    rw.Render()
    w = vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(w.GetOutputPort()); wr.Write()
