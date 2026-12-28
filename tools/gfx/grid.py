import sys
from PIL import Image,ImageDraw
sys.path.insert(0,'/home/claude/w/gfx')
f=int(sys.argv[1]);pfx=sys.argv[2] if len(sys.argv)>2 else 'n'
im=Image.open('/tmp/emu/%s_%d.ppm'%(pfx,f)) if False else None
