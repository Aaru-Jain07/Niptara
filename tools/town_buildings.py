import urllib.request, math, json, sys, gzip
from pmtiles.reader import Reader
import mapbox_vector_tile as mvt
URL='https://overturemaps-extras-us-west-2.s3.us-west-2.amazonaws.com/tiles/2026-12-16.0/buildings.pmtiles'
cache={}
def get(off,ln):
    r=urllib.request.Request(URL,headers={'Range':f'bytes={off}-{off+ln-1}'});return urllib.request.urlopen(r,timeout=60).read()
R=Reader(get)
def tile_xy(lat,lon,z):
    n=2**z;x=int((lon+180)/360*n);y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n);return x,y
def tile(z,x,y):
    d=R.get(z,x,y)
    if d is None: return []
    if d[:2]==b'\x1f\x8b': d=gzip.decompress(d)
    t=mvt.decode(d,default_options={'y_coord_down':True})
    out=[]
    for lname,layer in t.items():
        ext=layer.get('extent',4096)
        for f in layer['features']:
            g=f['geometry'];
            if g['type'] not in('Polygon','MultiPolygon'):continue
            polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
            for p in polys:
                ring=p[0]
                ll=[]
                for (px,py) in ring:
                    n=2**z;lon=(x+px/ext)/n*360-180;yy=(y+py/ext)/n;lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*yy))));ll.append((lat,lon))
                pr=f['properties'];out.append({'ll':ll,'h':pr.get('height'),'fl':pr.get('num_floors'),'src':(pr.get('sources') or '')[:60] if isinstance(pr.get('sources'),str) else '', 'cls':pr.get('class') or pr.get('subtype')})
    return out
if __name__=='__main__':
    print(R.header()['max_zoom'] if hasattr(R,'header') else '')
    for name,lat,lon in [('bhiwandi',19.2967,73.0631),('thane',19.2570,72.9760),('belapur',19.0220,73.0400)]:
        z=14;x,y=tile_xy(lat,lon,z);b=tile(z,x,y);hs=[f for f in b if f['h'] or f['fl']]
        print(name,len(b),'with height',len(hs), b[0] if b else '')

# build step (see README): collect(lat, lon, radius) around each place and write public/data/town.json
def collect(lat,lon,rad,z=14):
    x0,y0=tile_xy(lat,lon,z);seen=set();res=[]
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for f in tile(z,x0+dx,y0+dy):
                k=tuple(round(v,6) for v in f['ll'][0]);
                if k in seen: continue
                seen.add(k);res.append(f)
    kx=111320*math.cos(math.radians(lat));ky=110540;out=[]
    for f in res:
        pts=[((lo-lon)*kx,(la-lat)*ky) for la,lo in f['ll']]
        cx=sum(p[0] for p in pts)/len(pts);cy=sum(p[1] for p in pts)/len(pts)
        if cx*cx+cy*cy>rad*rad: continue
        h=f['h'] or ((f['fl'] or 0)*3.2) or 0
        src='osm' if 'OpenStreetMap' in f['src'] else 'google' if 'open_buildings' in f['src'] else 'ms' if 'ml_buildings' in f['src'] else 'o'
        flat=[]
        for p in pts[:-1]: flat+= [round(p[0],1),round(p[1],1)]
        out.append([round(h,1),{'osm':0,'google':1,'ms':2}.get(src,3)]+flat)
    return out
A={}
# find the tall cluster in Thane
import statistics
for name,lat,lon,rad in [('bhiwandi',19.2967,73.0631,420),('thane',19.2570,72.9760,520),('belapur',19.0220,73.0400,480)]:
    b=collect(lat,lon,rad);A[name]={'lat':lat,'lon':lon,'b':b}
    print(name,len(b),'tall',sum(1 for f in b if f[0]>0),'max',max(f[0] for f in b))
json.dump(A,open('public/data/town.json','w'),separators=(',',':'))
