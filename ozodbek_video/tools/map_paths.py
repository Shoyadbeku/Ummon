"""geoBoundaries GeoJSON -> SVG yo'llar (Mercator, 1000 birlik kenglik). python map_paths.py ADM1 ADM2 out"""
import json,math,sys
a1=json.load(open(sys.argv[1])); a2=json.load(open(sys.argv[2]))
m=lambda lo,la:(lo,math.degrees(math.log(math.tan(math.pi/4+math.radians(la)/2))))
def rings(g):
    return [r for p in ([g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]) for r in p[:1]]
pts=[m(*q[:2]) for f in a1["features"] for r in rings(f["geometry"]) for q in r]
x0=min(p[0] for p in pts);x1=max(p[0] for p in pts);y1=max(p[1] for p in pts);k=1000/(x1-x0)
def path(g,d=1):
    s=""
    for r in rings(g):
        last=None;c=[]
        for q in r:
            x,y=m(*q[:2]);p=(round((x-x0)*k,d),round((y1-y)*k,d))
            if p!=last:c.append(p);last=p
        if len(c)>3:s+="M"+"L".join(f"{x} {y}" for x,y in c)+"Z"
    return s
def cen(g):
    r=max(rings(g),key=len);c=[m(*q[:2]) for q in r];A=X=Y=0
    for (a,b),(e,f) in zip(c,c[1:]+c[:1]):
        z=a*f-e*b;A+=z;X+=(a+e)*z;Y+=(b+f)*z
    return [round((X/(3*A)-x0)*k,2),round((y1-Y/(3*A))*k,2)]
n=lambda f:f["properties"]["shapeName"]
AN=["Andijan","Ulugnar","Khadjaabad","Markhamat","Asaka","Shakhrixan","Boz","Djalalkuduk","Bulakbashi","Kurgantepa","Balikchi","Khanabad city","Altinkul","Andijan city","Izboskan","Paxtaabad"]
o=dict(regions=[dict(n=n(f),d=path(f["geometry"])) for f in a1["features"]],
 districts=[dict(n=n(f),d=path(f["geometry"],2),c=cen(f["geometry"])) for f in a2["features"] if n(f) in AN],
 andijan=cen(next(f for f in a1["features"] if n(f).startswith("Andijan"))["geometry"]),h=round(max((y1-p[1])*k for p in pts),1))
json.dump(o,open(sys.argv[3],"w"));print(o["andijan"],o["h"],[(d["n"],d["c"]) for d in o["districts"]],len(json.dumps(o)))
