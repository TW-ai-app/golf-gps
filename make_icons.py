import sys
from PIL import Image, ImageDraw
def icon(n,path):
    s=n/512; im=Image.new('RGBA',(n,n),'#123d24'); d=ImageDraw.Draw(im)
    d.ellipse([96*s,300*s,416*s,420*s],fill='#93d46c')                 # green
    d.ellipse([236*s,350*s,276*s,370*s],fill='#0d2e1b')                # hole
    d.rectangle([250*s,110*s,262*s,362*s],fill='#ffffff')              # pin
    d.polygon([(262*s,110*s),(380*s,150*s),(262*s,190*s)],fill='#ffd84a')  # flag
    d.ellipse([132*s,220*s,192*s,280*s],fill='#3b8cff',outline='#ffffff',width=max(2,int(10*s)))  # you
    im.save(path,optimize=True)
icon(192,sys.argv[1]+'/icon-192.png'); icon(512,sys.argv[1]+'/icon-512.png'); print('icons ok')