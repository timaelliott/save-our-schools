"""PDF map: small independent businesses within 1 mile of each recommended closure school.
Reads analysis/data/closure_schools_nearby_businesses_*.csv; writes analysis/maps/closure_schools_business_map.pdf.
Basemap tiles: Esri World Light Gray Canvas (cached in $TILES). Run from the repo root."""
import csv,math,os,io,time,collections,urllib.request,re,json
from PIL import Image
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle
REPO='/home/claude/save-our-schools'
rows=list(csv.DictReader(open(f'{REPO}/analysis/data/closure_schools_nearby_businesses_osm.csv')))
summ={r['school']:r for r in csv.DictReader(open(f'{REPO}/analysis/data/closure_schools_nearby_businesses_summary.csv'))}
pts=json.load(open(f'{REPO}/sources/osm/2026-12-02_closure_school_businesses/_manifest.json'))['school_points']
YEAR={'Beach':'fall 2027','Peninsula':'fall 2027','Sabin':'fall 2027','Buckman':'fall 2027','Creston':'fall 2027','Irvington':'fall 2027','Lewis':'fall 2028','Marysville':'fall 2028','Woodmere':'fall 2028','Rose City Park':'fall 2028'}
ORDER=sorted(pts, key=lambda s:-int(summ[s]['small_independent']))
GREEN='#1f8a3b'; RED='#d1342f'; INK='#1d1d1b'; MUTED='#6b6a64'
def gpx(lat,lon,z):
    n=256*2**z; x=(lon+180)/360*n
    y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
    return x,y
ESRI={'base':'https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
      'ref':'https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}'}
def tile(layer,z,x,y):
    TD=os.environ.get('TILES','/tmp/closure_map_tiles'); os.makedirs(TD,exist_ok=True); fn=f'{TD}/{layer}_{z}_{x}_{y}.png'
    if not os.path.exists(fn):
        for a in range(4):
            try:
                req=urllib.request.Request(ESRI[layer].format(z=z,x=x,y=y),headers={'User-Agent':'save-our-schools research map'})
                Image.open(io.BytesIO(urllib.request.urlopen(req,timeout=30).read())).convert('RGBA').save(fn); break
            except Exception as e: time.sleep(3)
    return Image.open(fn).convert('RGBA')
def basemap(x0,y0,x1,y1,z):
    # tiles fetched one zoom deeper for 2x resolution; 512 px per zoom-z tile
    tx0,ty0,tx1,ty1=int(x0//256),int(y0//256),int(x1//256),int(y1//256)
    W=(tx1-tx0+1)*512; H=(ty1-ty0+1)*512
    im=Image.new('RGBA',(W,H),'white')
    for tx in range(tx0*2,tx1*2+2):
        for ty in range(ty0*2,ty1*2+2):
            pos=((tx-tx0*2)*256,(ty-ty0*2)*256)
            im.alpha_composite(tile('base',z+1,tx,ty),pos)
            im.alpha_composite(tile('ref',z+1,tx,ty),pos)
    return im.convert('RGB'),(tx0*256,(tx1+1)*256,(ty1+1)*256,ty0*256)
def rpx(lat,z,m=1609.34): return m/(156543.03392*math.cos(math.radians(lat))/2**z)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
OUT=os.environ.get('OUT','analysis/maps/closure_schools_business_map.pdf'); pdf=PdfPages(OUT)
# ---------- overview page
z=12
lats=[v['lat'] for v in pts.values()]; lons=[v['lon'] for v in pts.values()]
xs,ys=zip(*[gpx(a,b,z) for a,b in zip(lats,lons)])
pad=110
x0,x1,y0,y1=min(xs)-pad,max(xs)+pad,min(ys)-pad,max(ys)+pad
fig=plt.figure(figsize=(11,8.5))
ax=fig.add_axes([0.03,0.06,0.58,0.82])
im,ext=basemap(x0,y0,x1,y1,z); ax.imshow(im,extent=ext,interpolation='lanczos')
for s,v in pts.items():
    x,y=gpx(v['lat'],v['lon'],z)
    ax.add_patch(Circle((x,y),rpx(v['lat'],z),facecolor=RED,alpha=0.10,edgecolor=RED,lw=0.8))
    sm=[r for r in rows if r['school']==s and r['size_class'].startswith('small')]
    bx,by=zip(*[gpx(float(r['business_lat']),float(r['business_lon']),z) for r in sm])
    ax.scatter(bx,by,s=2.5,c=RED,lw=0,alpha=0.8,zorder=3)
    ax.scatter([x],[y],s=70,c=GREEN,edgecolors='white',linewidths=1.2,zorder=5)
    dx,ha=(14,'left') if s not in ('Irvington','Lewis') else (-14,'right')
    dy=-12 if s=='Irvington' else (-12 if s=='Woodmere' else 0)
    ax.annotate(s,(x,y),xytext=(dx,dy),textcoords='offset points',ha=ha,va='center',fontsize=9,fontweight='bold',color=INK,
        bbox=dict(boxstyle='round,pad=0.2',fc='white',ec='none',alpha=0.85),zorder=6)
ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_axis_off()
fig.text(0.03,0.93,'Small businesses near the 10 PPS schools recommended for closure',fontsize=17,fontweight='bold',color=INK)
fig.text(0.03,0.895,'Green: school. Red: small independent shops, restaurants, cafés, bars and service storefronts. Shaded circle: 1 mile.',fontsize=9.5,color=MUTED)
tx=0.64
fig.text(tx,0.86,'Summary',fontsize=13,fontweight='bold',color=INK)
uniq={r['osm_id']:r for r in rows if r['size_class'].startswith('small')}
cat=collections.Counter(r['category'] for r in uniq.values())
lines=[f"{len(uniq):,} distinct small independent businesses sit within",
       "a mile of at least one of the ten schools:",
       f"  • {cat['Food & drink (restaurant/cafe/bar)']:,} restaurants, cafés and bars",
       f"  • {cat['Retail store (goods)']:,} shops",
       f"  • {cat['Personal service storefront']:,} salons, barbers and other services",
       f"  • {cat['Food retail (grocery/specialty food)']:,} grocery and specialty food",
       f"  • {cat['Automotive']:,} automotive",""]
for i,l in enumerate(lines): fig.text(tx,0.82-i*0.028,l,fontsize=10,color=INK)
y=0.82-len(lines)*0.028-0.01
fig.text(tx,y,'School (closes)',fontsize=9,fontweight='bold',color=MUTED); fig.text(tx+0.20,y,'≤1 mi',fontsize=9,fontweight='bold',color=MUTED,ha='right'); fig.text(tx+0.28,y,'≤½ mi',fontsize=9,fontweight='bold',color=MUTED,ha='right')
for i,s in enumerate(ORDER):
    yy=y-0.026*(i+1)
    fig.text(tx,yy,f"{s} ({YEAR[s].replace('fall ','')})",fontsize=9.5,color=INK)
    fig.text(tx+0.20,yy,summ[s]['small_independent'],fontsize=9.5,ha='right',color=INK)
    fig.text(tx+0.28,yy,summ[s]['small_within_0.5mi'],fontsize=9.5,ha='right',color=INK)
yy-=0.04
note=("Circles overlap (Irvington–Sabin; Lewis–Woodmere–Marysville), so per-school counts should not be added. "
      "A count shows how much small business is near a school, not how much depends on it; the half-mile figure is the closer proxy for "
      "walk-by trade from school families and staff.")
import textwrap
for i,l in enumerate(textwrap.wrap(note,62)): fig.text(tx,yy-i*0.022,l,fontsize=8.5,color=MUTED)
fig.text(0.03,0.032,'Businesses: OpenStreetMap contributors (ODbL), Overpass pull Dec 2, 2026; chains and large-format stores excluded. School points: City of Portland address points.',fontsize=6.5,color=MUTED)
fig.text(0.03,0.016,'Closures: PPS superintendent recommendation, Nov 13, 2026. Basemap: Esri, HERE, Garmin, © OpenStreetMap contributors.',fontsize=6.5,color=MUTED)
pdf.savefig(fig); plt.close(fig)
# ---------- per-school pages
def street(a):
    a=re.sub(r'^\d+[A-Z]?\s+','',a.strip())
    for k,v in {'Southeast ':'SE ','Northeast ':'NE ','North ':'N ','Boulevard':'Blvd','Avenue':'Ave','Street':'St','Highway':'Hwy'}.items(): a=a.replace(k,v)
    return a
def nice(a):
    t=a.title()
    t=re.sub(r'\b(Ne|Se|Nw|Sw)\b',lambda m:m.group(1).upper(),t)
    return re.sub(r'(\d)(St|Nd|Rd|Th)\b',lambda m:m.group(1)+m.group(2).lower(),t)
CATLAB={'Food & drink (restaurant/cafe/bar)':'Restaurants, cafés & bars','Retail store (goods)':'Shops','Personal service storefront':'Salons & services','Food retail (grocery/specialty food)':'Grocery & specialty food','Automotive':'Automotive'}
for s in ORDER:
    v=pts[s]; z=15
    sx,sy=gpx(v['lat'],v['lon'],z); R=rpx(v['lat'],z)
    half=R*1.18
    fig=plt.figure(figsize=(11,8.5))
    ax=fig.add_axes([0.03,0.06,0.58,0.80])
    x0,x1=sx-half,sx+half; y0,y1=sy-half*0.80/0.58*8.5/11*0.58/0.80*1.0,sy+half
    y0=sy-half; 
    im,ext=basemap(x0,y0,x1,y1,z); ax.imshow(im,extent=ext,interpolation='lanczos')
    ax.add_patch(Circle((sx,sy),R,facecolor=RED,alpha=0.09,edgecolor=RED,lw=1.2,zorder=2))
    ax.add_patch(Circle((sx,sy),R/2,facecolor='none',edgecolor=RED,lw=0.8,ls=(0,(4,3)),alpha=0.8,zorder=2))
    rs=[r for r in rows if r['school']==s]; sm=[r for r in rs if r['size_class'].startswith('small')]
    bx,by=zip(*[gpx(float(r['business_lat']),float(r['business_lon']),z) for r in sm])
    ax.scatter(bx,by,s=14,c=RED,edgecolors='white',linewidths=0.4,zorder=3)
    ax.scatter([sx],[sy],s=200,c=GREEN,marker='o',edgecolors='white',linewidths=2,zorder=5)
    ax.annotate(f'{s} Elementary',(sx,sy),xytext=(0,14),textcoords='offset points',ha='center',fontsize=10,fontweight='bold',color=GREEN,
        bbox=dict(boxstyle='round,pad=0.25',fc='white',ec=GREEN,lw=0.8),zorder=6)
    ax.annotate('½ mi',(sx+R/2*0.707,sy-R/2*0.707),fontsize=7.5,color=RED,ha='left',va='bottom')
    ax.annotate('1 mi',(sx+R*0.707,sy-R*0.707),fontsize=7.5,color=RED,ha='left',va='bottom')
    ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_axis_off()
    fig.text(0.03,0.93,f'{s} Elementary: small businesses within one mile',fontsize=17,fontweight='bold',color=INK)
    fig.text(0.03,0.895,f"{nice(pts[s]['address'])}, Portland · recommended to close {YEAR[s]}",fontsize=10,color=MUTED)
    tx=0.64; o=summ[s]
    fig.text(tx,0.86,'Business impact nearby',fontsize=13,fontweight='bold',color=INK)
    fig.text(tx,0.80,o['small_independent'],fontsize=30,fontweight='bold',color=RED)
    fig.text(tx+0.085,0.81,'small independent businesses\nwithin 1 mile',fontsize=9.5,color=INK,va='center')
    fig.text(tx,0.735,o['small_within_0.5mi'],fontsize=22,fontweight='bold',color=RED)
    fig.text(tx+0.085,0.745,'within ½ mile (walk-by trade)',fontsize=9.5,color=INK,va='center')
    c=collections.Counter(r['category'] for r in sm)
    y=0.68
    for k in ['Food & drink (restaurant/cafe/bar)','Retail store (goods)','Personal service storefront','Food retail (grocery/specialty food)','Automotive']:
        fig.text(tx,y,CATLAB[k],fontsize=9.5,color=INK); fig.text(tx+0.335,y,str(c[k]),fontsize=9.5,color=INK,ha='right')
        w=0.10*c[k]/max(c.values()); fig.add_artist(plt.Rectangle((tx+0.185,y-0.002),w,0.012,transform=fig.transFigure,color=RED,alpha=0.75)); y-=0.026
    # corridors
    st=collections.Counter(street(r['business_address']) for r in sm if r['business_address'])
    top=[k for k,_ in st.most_common(3)]
    near=sorted([r for r in sm if float(r['distance_mi'])<=0.5],key=lambda r:float(r['distance_mi']))
    others=collections.Counter()
    for r in sm:
        for t in filter(None,r['also_within_1mi_of'].split('; ')): others[t]+=1
    y-=0.012
    bul=[]
    if top: bul.append('Main corridors: '+', '.join(top)+'.')
    if near: bul.append('Closest: '+', '.join(r['business_name'] for r in near[:4])+'.')
    if others: bul.append('Shared with other closures: '+', '.join(f"{k} ({n})" for k,n in others.most_common())+' of these businesses also sit within a mile of that school.')
    nl=int(o['large_format_independent']); bul.append(f"Not counted: {o['chains']} chain locations and {nl} large-format store{'s' if nl!=1 else ''} in the same circle.")
    import textwrap
    for b in bul:
        for i,l in enumerate(textwrap.wrap(b,54)):
            fig.text(tx+(0 if i==0 else 0.012),y,('• ' if i==0 else '')+l,fontsize=9,color=INK); y-=0.022
        y-=0.006
    for i,l in enumerate(textwrap.wrap('Counts show business presence near the school, not dependence on it. Business data from OpenStreetMap may be incomplete; chain detection is heuristic.',66)):
        fig.text(tx,0.10-i*0.019,l,fontsize=7.5,color=MUTED)
    fig.text(0.03,0.032,'Businesses: OpenStreetMap contributors (ODbL), Dec 2, 2026; red dots exclude chains and large-format stores. School point: City of Portland address point.',fontsize=6.5,color=MUTED)
    fig.text(0.03,0.016,'Basemap: Esri, HERE, Garmin, © OpenStreetMap contributors. Data: analysis/data/closure_schools_nearby_businesses_osm.csv (timaelliott/save-our-schools).',fontsize=6.5,color=MUTED)
    pdf.savefig(fig); plt.close(fig)
pdf.close(); print('wrote',OUT)
