import math,os,urllib.request,io,sys,time
from PIL import Image
URL="https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg"
def ll2px(lon,lat,z):
    n=256*2**z; x=(lon+180)/360*n
    y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
    return x,y
def mosaic(lon0,lat0,lon1,lat1,z,out):
    x0,y0=ll2px(lon0,lat1,z); x1,y1=ll2px(lon1,lat0,z)
    tx0,ty0,tx1,ty1=int(x0//256),int(y0//256),int(x1//256),int(y1//256)
    W=(tx1-tx0+1)*256; H=(ty1-ty0+1)*256; im=Image.new('RGB',(W,H))
    os.makedirs('tiles_cache',exist_ok=True)
    for tx in range(tx0,tx1+1):
        for ty in range(ty0,ty1+1):
            fn=f'tiles_cache/{z}_{tx}_{ty}.jpg'
            if not os.path.exists(fn):
                for a in range(5):
                    try:
                        d=urllib.request.urlopen(urllib.request.Request(URL.format(z=z,x=tx,y=ty),headers={'User-Agent':'NewsVideoResearch/1.0'}),timeout=60).read(); open(fn,'wb').write(d); break
                    except Exception as e: time.sleep(2+a*3)
            try: im.paste(Image.open(fn),((tx-tx0)*256,(ty-ty0)*256))
            except Exception as e: print('miss',fn,e)
    im=im.crop((int(x0-tx0*256),int(y0-ty0*256),int(x1-tx0*256),int(y1-ty0*256)))
    im.save(out,quality=93); print(out,im.size,'origin_px',x0,y0,'z',z)
    open(out+'.meta','w').write(f'{x0} {y0} {z}')
if __name__=='__main__':
    a=sys.argv; mosaic(float(a[1]),float(a[2]),float(a[3]),float(a[4]),int(a[5]),a[6])
