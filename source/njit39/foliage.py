"""Refresh the packed shoot atlas after the close-up shading pass."""
import bpy
from pathlib import Path
D=Path(__file__).resolve().parents[2]/'build39'
im=bpy.data.images['Shoot.png']
im.unpack(method='REMOVE')
im.filepath=str(D/'Shoot.png');im.reload();im.pack()
assert im.size[0]==1024
print(im.packed_file.size)

