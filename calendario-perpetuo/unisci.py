"""Unisce piastra + 50 pioli in base.stl con manifold3d (molto più veloce del CGAL di OpenSCAD 2021).

Uso:  python3 unisci.py   (dalla cartella calendario-perpetuo, con openscad nel PATH)
"""
import os, re, subprocess, tempfile
import numpy as np, trimesh, manifold3d as mf

qui = os.path.dirname(os.path.abspath(__file__))
scad = os.path.join(qui, "calendario.scad")
tmp = tempfile.mkdtemp()

def esporta(parte, out):
    r = subprocess.run(["openscad", "-D", f'parte="{parte}"', "-o", out, scad],
                       capture_output=True, text=True)
    return r.stderr

def carica(path):
    m = trimesh.load(path, force="mesh")
    m.merge_vertices()
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                               tri_verts=np.asarray(m.faces, np.uint32)))

esporta("piastra", f"{tmp}/piastra.stl")
esporta("piolo1", f"{tmp}/piolo1.stl")
log = esporta("posizioni", f"{tmp}/pos.csg")
posizioni = [tuple(map(float, p)) for p in re.findall(r"POS = \[([\d.\-]+), ([\d.\-]+)\]", log)]
assert len(posizioni) == 50, len(posizioni)

piolo = carica(f"{tmp}/piolo1.stl")
base = mf.Manifold.batch_boolean([carica(f"{tmp}/piastra.stl")] +
                                 [piolo.translate((x, y, 0)) for x, y in posizioni],
                                 mf.OpType.Add)
mesh = base.to_mesh()
out = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
out.export(os.path.join(qui, "base.stl"))
print(f"base.stl: {len(out.faces)} triangoli, volume pieno {out.volume/1000:.1f} cm3, stagno={out.is_watertight}")
