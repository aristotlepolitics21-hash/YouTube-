import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
bpy.ops.wm.read_factory_settings(use_empty=True); build_crowd('/root/work/crowd.blend'); print('CROWD',os.path.getsize('/root/work/crowd.blend'))
