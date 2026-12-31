import bpy,runpy
from pathlib import Path
bpy.context.scene['galleries40']=True
runpy.run_path(str(Path(__file__).with_name('review.py')),run_name='__main__')
