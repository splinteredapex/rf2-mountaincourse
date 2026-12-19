"""The whole lap as map plans: one sheet per 250 m with our line and stations, and a count of what is mapped beside the road.

    pip install --target <folder> osmium        # once; or into any environment
    python tools/map_sheets.py work/refpack/osm/iom.osm.pbf [<folder>]

The map is OpenStreetMap (ODbL), from https://download.geofabrik.de/europe/isle-of-man-latest.osm.pbf. Sheets go to
work/refpack/lap, named by their first station. Run it from the top of the main checkout.
"""
import os
import sys
if len(sys.argv) < 2:
    raise SystemExit(__doc__)
if len(sys.argv) > 2:
    sys.path.insert(0, sys.argv[2])
os.makedirs('work/refpack/lap', exist_ok=True)
import osmium,csv,json,numpy as np
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
r=list(csv.DictReader(open('data/course_centreline.csv'))); S=np.array([float(x['station_m']) for x in r]); A=np.array([float(x['lat']) for x in r]); O=np.array([float(x['lon']) for x in r])
a0=54.23; kx=111320*np.cos(np.radians(a0)); X=(O+4.5)*kx; Y=(A-a0)*111320
line=LineString(list(zip(X,Y))); cor=line.buffer(160); L=S[-1]
W=[];Nn=[]
for o in osmium.FileProcessor(sys.argv[1]).with_locations():
    t=dict(o.tags)
    if not t: continue
    if o.is_node():
        p=((o.location.lon+4.5)*kx,(o.location.lat-a0)*111320)
        if cor.intersects(Point(p)): Nn.append((p,t,str(o.timestamp)[:10]))
    elif o.is_way():
        c=[((n.location.lon+4.5)*kx,(n.location.lat-a0)*111320) for n in o.nodes if n.location.valid()]
        if len(c)>1:
            g=LineString(c)
            if cor.intersects(g): W.append((c,g,t,str(o.timestamp)[:10]))
near=line.buffer(15); cnt=Counter(); m=Counter()
for c,g,t,e in W:
    if 'barrier' in t: m['barrier '+t['barrier']]+=g.intersection(near).length
    if 'building' in t and g.distance(line)<60: cnt['buildings within 60 m']+=1
    if t.get('highway') in('footway','path') and g.distance(line)<15: m['footway']+=g.intersection(near).length
for p,t,e in Nn:
    if Point(p).distance(line)<20:
        for q in('highway','barrier','natural','traffic_sign','power'):
            if q in t: cnt[f'{q}={t[q]}']+=1
ed=sorted(e for *_,e in W)
print(len(W),'ways',len(Nn),'nodes in corridor; edited in 2026:',sum(e>='2026' for e in ed),' newest',ed[-1])
print({k:round(v) for k,v in m.most_common(12)}); print(dict(cnt.most_common(28)))
f=ImageFont.truetype('arial.ttf',15); fb=ImageFont.truetype('arialbd.ttf',19); N=1400; STEP=250; HALF=150; k=N/(2*HALF)
COL={'trunk':'#e08a3c','primary':'#e8b060','secondary':'#e8d060','unclassified':'#999','residential':'#999','tertiary':'#e8d060','service':'#c4c4c4','footway':'#d05050','path':'#d05050','track':'#a08050','cycleway':'#5060d0'}
tree=STRtree([g for _,g,_,_ in W]); from shapely.geometry import box
ix=[]
for i,s in enumerate(np.arange(STEP/2,L,STEP)):
    cx,cy=np.interp(s,S,X),np.interp(s,S,Y); P=lambda p:(N/2+(p[0]-cx)*k,N/2-(p[1]-cy)*k)
    im=Image.new('RGB',(N,N+36),'white'); g=ImageDraw.Draw(im); lab={}
    for w in sorted((W[j] for j in tree.query(box(cx-HALF,cy-HALF,cx+HALF,cy+HALF))),key=lambda w:'highway' in w[2]):
        c=[P(p) for p in w[0]]; t=w[2]
        if 'building' in t: g.polygon(c,fill='#e6dcd2',outline='#8a7a6a') if len(c)>2 else None
        elif 'barrier' in t: g.line(c,fill={'hedge':'#2a7a2a','fence':'#b08020'}.get(t['barrier'],'#333'),width=3)
        elif 'highway' in t:
            h=t['highway']; g.line(c,fill=COL.get(h,'#bbb'),width=8 if h in('trunk','primary','secondary','tertiary','unclassified','residential') else 3); n=(t.get('name','')+' '+t.get('ref','')).strip()
            q=c[len(c)//2]
            if n and 0<q[0]<N and 0<q[1]<N: lab[n]=q
        elif 'waterway' in t: g.line(c,fill='#4090e0',width=3)
        elif t.get('natural') in('wood','scrub','water') or t.get('landuse') in('forest','meadow','farmland'): g.line(c,fill='#8fc08f',width=2)
    a=(S>s-230)&(S<s+230); g.line([P(p) for p in zip(X[a],Y[a])],fill='#0040ff',width=2)
    for q in range(int(max(0,s-200)//20*20),int(min(L,s+220)),20):
        p=P((np.interp(q,S,X),np.interp(q,S,Y))); g.ellipse((p[0]-3,p[1]-3,p[0]+3,p[1]+3),fill='#0040ff'); g.text((p[0]+5,p[1]-8),str(q),fill='#0040ff',font=f)
    for p,t,e in Nn:
        h=t.get('highway') or t.get('barrier') or t.get('natural') or ('sign' if 'traffic_sign' in t else '')
        x,y=P(p)
        if h and 0<x<N and 0<y<N: g.rectangle((x-4,y-4,x+4,y+4),fill={'traffic_signals':'#d00','mini_roundabout':'#a0a','crossing':'#080','tree':'#4a4'}.get(h,'#777')); (h!='tree') and g.text((x+7,y+2),h,fill='black',font=f)
    for n,q in lab.items(): g.text((q[0]+4,q[1]+8),n,fill='#a04000',font=f)
    g.rectangle((0,N,N,N+36),fill='white'); g.text((8,N+8),f"{int(s-STEP/2)} to {int(min(L,s+STEP/2))} m; {2*HALF} m square, north up. Map (c) OpenStreetMap contributors, ODbL. Blue: our line",fill='black',font=fb)
    fn=f"{int(s-STEP/2):05d}.png"; im.save('work/refpack/lap/'+fn); ix.append(fn)
print(len(ix),'sheets')
