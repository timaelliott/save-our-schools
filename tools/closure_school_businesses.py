"""Small businesses within 1 mile of the ten schools recommended for closure (Nov 13, 2026).
Reads the archived Overpass pulls in sources/osm/2026-12-02_closure_school_businesses/ and writes
analysis/data/closure_schools_nearby_businesses_osm.csv (one row per school x business) and
analysis/data/closure_schools_nearby_businesses_summary.csv. Run from the repo root."""
import json,glob,csv,math,re,collections
import os
SRC='sources/osm/2026-12-02_closure_school_businesses'
S=json.load(open(f'{SRC}/_manifest.json'))['school_points']
R=1609.34
def hav(a,b,c,d):
    p=math.pi/180; x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2
    return 2*6371008.8*math.asin(math.sqrt(x))
EXCLUDE={'vacant','no','disused','storage_rental','funeral_directors','yes;vacant'}
FOOD_DRINK={'restaurant','fast_food','bar','pub','cafe','ice_cream','biergarten','food_court'}
FOOD_RETAIL={'convenience','supermarket','bakery','deli','butcher','greengrocer','alcohol','wine','cheese','seafood','tea','coffee','beverages','pastry','confectionery','chocolate','grocery','general','farm','frozen_food','spices','health_food','food','dairy','nutrition_supplements'}
SERVICE={'hairdresser','beauty','tattoo','massage','laundry','dry_cleaning','tailor','pet_grooming','nails','cosmetics_service','piercing','locksmith','copyshop','photo','shoe_repair','hearing_aids','optician','rental','ticket','travel_agency','pawnbroker','money_lender','repair','hairdresser_supply'}
AUTO={'car_repair','car','car_parts','tyres','motorcycle','fuel','car_wash','motorcycle_repair','boat','truck'}
LARGE={'supermarket','department_store','mall','wholesale','car','doityourself','garden_centre'}
CHAINS=[r"starbucks",r"mcdonald",r"subway",r"burger king",r"taco bell",r"wendy",r"jack in the box",r"dutch bros",r"safeway",r"fred meyer",r"qfc",r"albertsons",r"walgreens",r"\bcvs\b",r"rite aid",r"7-eleven",r"plaid pantry",r"dollar tree",r"dollar general",r"grocery outlet",r"trader joe",r"whole foods",r"new seasons",r"natural grocers",r"chipotle",r"panera",r"domino",r"pizza hut",r"papa john",r"little caesars",r"popeyes",r"\bkfc\b",r"carl's jr",r"arby",r"sonic drive",r"baskin",r"dairy queen",r"jimmy john",r"jersey mike",r"qdoba",r"blaze pizza",r"mod pizza",r"les schwab",r"jiffy lube",r"o'reilly",r"autozone",r"napa auto",r"great clips",r"supercuts",r"sport clips",r"gamestop",r"t-mobile",r"verizon",r"at&t",r"cricket wireless",r"metro by",r"bi-mart",r"target",r"walmart",r"goodwill",r"petco",r"petsmart",r"burgerville",r"stumptown",r"salt & straw",r"grand central bak",r"pizzicato",r"elmer's(?: restaurant)?$",r"peet's",r"chevron",r"shell$",r"arco\b",r"76\b(?! )",r"bp\b",r"h&r block",r"ups store",r"fedex",r"cost plus",r"ross dress",r"marshalls",r"tj maxx",r"big 5",r"rei\b",r"powell's",r"blue star donut",r"voodoo doughnut",r"jamba",r"panda express",r"five guys",r"shake shack",r"wingstop",r"chick-fil-a",r"cold stone",r"sizzle pie",r"pastini",r"killer burger",r"laughing planet",r"pine state biscuits",r"either/or",r"nectar cannabis",r"oregrown",r"chalice farms",r"kaleafa",r"mint cannabis",r"serra\b",r"electric lettuce",r"green muse",r"zips cannabis",r"nectar$",r"cricket$",r"hand and stone",r"massage envy",r"european wax",r"the joint chiropractic",r"orangetheory",r"mattress firm",r"sleep country",r"sherwin",r"miller paint",r"rodda paint",r"key bank",r"umpqua",r"u-haul",r"enterprise rent",r"budget rent"]
CH=re.compile(r'(?<![a-z0-9])(?:'+'|'.join(CHAINS)+r')',re.I)
rows=[]; summary=[]
allbiz=collections.defaultdict(set)
for s,v in S.items():
    d=json.load(open(f"{SRC}/overpass_{s.replace(' ','_')}.json"))
    seen=set()
    for e in d['elements']:
        key=(e['type'],e['id'])
        if key in seen: continue
        seen.add(key); t=e.get('tags',{})
        la=e.get('lat') or e.get('center',{}).get('lat'); lo=e.get('lon') or e.get('center',{}).get('lon')
        if la is None: continue
        dist=hav(v['lat'],v['lon'],la,lo)
        if dist>R: continue
        if 'shop' in t: tag='shop'; val=t['shop']
        elif 'amenity' in t: tag='amenity'; val=t['amenity']
        else: tag='craft'; val=t.get('craft','')
        name=t.get('name','').strip()
        if val in EXCLUDE or not name: continue
        if tag=='amenity' and val in FOOD_DRINK: cat='Food & drink (restaurant/cafe/bar)'
        elif tag=='craft': cat='Food & drink (restaurant/cafe/bar)' if val in ('brewery','winery','distillery') else 'Food retail (grocery/specialty food)'
        elif val in FOOD_RETAIL: cat='Food retail (grocery/specialty food)'
        elif val in SERVICE: cat='Personal service storefront'
        elif val in AUTO: cat='Automotive'
        else: cat='Retail store (goods)'
        brand=t.get('brand',''); bw=t.get('brand:wikidata','')
        chain = bool(brand or bw or CH.search(name))
        large = val in LARGE
        size = 'chain' if chain else ('large-format independent' if large else 'small independent (likely)')
        addr=' '.join(x for x in [t.get('addr:housenumber',''),t.get('addr:street','')] if x)
        rows.append(dict(school=s,school_address=v['address'],school_lat=v['lat'],school_lon=v['lon'],
            business_name=name,business_lat=round(la,6),business_lon=round(lo,6),business_address=addr,
            business_type=val.replace('_',' '),osm_tag=f'{tag}={val}',category=cat,size_class=size,brand=brand,
            distance_mi=round(dist/1609.344,3),osm_id=f"{e['type']}/{e['id']}",osm_url=f"https://www.openstreetmap.org/{e['type']}/{e['id']}",
            website=t.get('website','') or t.get('contact:website','')))
        allbiz[f"{e['type']}/{e['id']}"].add(s)
for r in rows:
    others=sorted(allbiz[r['osm_id']]-{r['school']}); r['also_within_1mi_of']='; '.join(others)
rows.sort(key=lambda r:(r['school'],r['distance_mi']))
cols=list(rows[0].keys())
w=csv.DictWriter(open('analysis/data/closure_schools_nearby_businesses_osm.csv','w',newline=''),fieldnames=cols); w.writeheader(); w.writerows(rows)
cats=['Retail store (goods)','Food retail (grocery/specialty food)','Food & drink (restaurant/cafe/bar)','Personal service storefront','Automotive']
out=[]
for s in S:
    rs=[r for r in rows if r['school']==s]; sm=[r for r in rs if r['size_class']=='small independent (likely)']
    o=dict(school=s,school_lat=S[s]['lat'],school_lon=S[s]['lon'],all_named_businesses=len(rs),small_independent=len(sm))
    for c in cats: o['small_'+c.split(' (')[0].lower().replace(' & ','_').replace(' ','_')]=sum(1 for r in sm if r['category']==c)
    o['small_core_retail_food']=sum(1 for r in sm if r['category'] in cats[:3])
    o['small_within_0.5mi']=sum(1 for r in sm if r['distance_mi']<=0.5)
    o['chains']=sum(1 for r in rs if r['size_class']=='chain'); o['large_format_independent']=sum(1 for r in rs if r['size_class']=='large-format independent')
    out.append(o)
out.sort(key=lambda o:-o['small_independent'])
w=csv.DictWriter(open('analysis/data/closure_schools_nearby_businesses_summary.csv','w',newline=''),fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
for o in out: print(o)
print('rows',len(rows),'unique businesses',len(allbiz))
