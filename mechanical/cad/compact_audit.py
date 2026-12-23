"""Read stored BREP without executing donor macros. Pass path to SovGVD hardware."""
from pathlib import Path
import csv
import io
import sys
import zipfile
import xml.etree.ElementTree as ET

from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopoDS import TopoDS

def inspect(folder):
    rows = []
    for path in ('body/small_dog.FCStd', 'tools/leg_calib.FCStd', 'tools/servo_calib.FCStd'):
        with zipfile.ZipFile(folder / path) as archive:
            doc = ET.fromstring(archive.read('Document.xml'))
            for obj in doc.find('ObjectData'):
                label = obj.find("./Properties/Property[@name='Label']/String")
                if label is None:
                    continue
                name = label.get('value')
                if name.startswith('involutegear'):
                    for param in ('module','teeth'):
                        value = obj.find(f"./Properties/Property[@name='{param}']")[0].get('value')
                        rows.append([path,name,param,float(value),'','',''])
                if not obj.get('name').startswith('Body'):
                    continue
                part = obj.find("./Properties/Property[@name='Shape']/Part")
                if part is None or not (raw := archive.read(part.get('file'))):
                    continue
                shape = TopoDS_Shape()
                BRepTools.Read_s(shape, io.BytesIO(raw), BRep_Builder())
                assert not shape.IsNull() and BRepCheck_Analyzer(shape).IsValid(), name
                bounds = Bnd_Box()
                BRepBndLib.AddOptimal_s(shape,bounds)
                box = bounds.Get()
                rows.append([path,name,'XYZ',*[round(box[i+3]-box[i],3) for i in range(3)],part.get('file')])
                faces = TopExp_Explorer(shape, TopAbs_FACE)
                while faces.More():
                    surface = BRepAdaptor_Surface(TopoDS.Face_s(faces.Current()))
                    faces.Next()
                    if surface.GetType()!=GeomAbs_Cylinder:
                        continue
                    cylinder = surface.Cylinder()
                    if cylinder.Radius()<3:
                        continue
                    rows.append([path,name,'Ø'+str(round(2*cylinder.Radius(),3)),
                                 *[round(x,3) for x in cylinder.Location().Coord()],
                                 round(surface.LastVParameter()-surface.FirstVParameter(),3)])
    assert sum(r[2]=='XYZ' for r in rows)==11
    assert sorted(r[3] for r in rows if r[2]=='teeth')==[19,38]
    return rows

if __name__=='__main__':
    rows=inspect(Path(sys.argv[1]))
    with open('reports/COMPACT_CAD.csv','w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,delimiter=';').writerows([['Файл','Объект','Тип','X или значение','Y','Z','BREP или длина участка по оси, мм'],*rows])

