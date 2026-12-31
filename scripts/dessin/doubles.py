"""Les doubles traits noirs verticaux d'une image (R, 31/12) : python3 doubles.py <png>, à lancer avant de montrer un bâtiment fait de plusieurs corps"""
import sys, numpy as np
sys.path.insert(0,'.')
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA'); a=np.array(im); px,py=map(int,im.info.get('pied', Image.open(sys.argv[1]).info.get('pied','0,0')).split(','))
n=(a[...,3]>250)&(a[...,:3].max(-1)<8); d=n[:,:-1]&n[:,1:]
print(a.shape,'pied',px,py)
for x in range(d.shape[1]):
    y=0
    while y<d.shape[0]:
        if d[y,x]:
            z=y
            while z<d.shape[0] and d[z,x]: z+=1
            if z-y>=14: print('x',x-px,'y',y-py,z-py, 'g',a[(y+z)//2,max(x-1,0)][:4].tolist(),'d',a[(y+z)//2,min(x+2,a.shape[1]-1)][:4].tolist())
            y=z
        y+=1
