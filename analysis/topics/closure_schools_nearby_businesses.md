# Small businesses within 1 mile of the ten schools recommended for closure

Built Dec 2, 2026 to gauge the local economic footprint around the ten elementary schools in the superintendent's Nov 13 recommendation (Beach, Peninsula, Sabin, Buckman, Creston, Irvington, Lewis, Marysville, Woodmere, Rose City Park) [BB:14695483 p.2](https://meetings.boardbook.org/Documents/DownloadPDF/14695483?org=915#page=2). The East Sylvan building is not included because it does not house a neighborhood school.

**Data**
- [`data/closure_schools_nearby_businesses_osm.csv`](../data/closure_schools_nearby_businesses_osm.csv): one row per school × business (2,896 rows; 2,542 distinct businesses). Columns: school, school address and lat/lng, business name, lat/lng, address, type (OSM tag), category, size class, brand, straight-line distance in miles, OSM link, website, and the other closure schools the business is also within a mile of.
- [`data/closure_schools_nearby_businesses_summary.csv`](../data/closure_schools_nearby_businesses_summary.csv): counts per school.
- Map (PDF, 11 pages: overview + one page per school): [`maps/closure_schools_business_map.pdf`](../maps/closure_schools_business_map.pdf), built by `tools/closure_business_map.py`.
- Raw pulls and query text: `sources/osm/2026-12-02_closure_school_businesses/` (OpenStreetMap via the Overpass API, data as of 2026-12-02 17:3x UTC; ODbL). Rebuild with `python3 tools/closure_school_businesses.py`.

**Method**
- School points: City of Portland address points for each school's street address (Portland Maps BDS_Address).
- Businesses: every named OSM feature tagged `shop=*`, `amenity` = cafe, restaurant, fast_food, bar, pub, ice_cream, biergarten or food_court, or `craft` = brewery, winery, distillery, within 1 mile (1,609 m, straight line). Vacant shops, storage units and funeral homes are dropped, as are unnamed features.
- Categories: retail store (goods); food retail (grocery, bakery, specialty food, convenience); food & drink (restaurant, cafe, bar); personal-service storefront (salon, barber, laundry, tattoo, optician and similar); automotive.
- Size class: **chain** if OSM carries a brand tag or the name matches a list of national and regional chains (including Portland multi-site brands such as Burgerville, New Seasons, Stumptown); **large-format independent** for supermarkets, department stores, malls, car dealers, home and garden centers; everything else **small independent (likely)**. OSM has no employee or revenue data, so "small" is an inference.

**Results** (small independents = likely small, locally owned storefronts)

| School | All named businesses | Small independent | of which retail/food/drink | Small within ½ mile | Chains |
|---|---|---|---|---|---|
| Buckman | 744 | 669 | 569 | 172 | 66 |
| Sabin | 371 | 345 | 276 | 26 | 22 |
| Marysville | 335 | 259 | 192 | 78 | 57 |
| Irvington | 318 | 251 | 182 | 73 | 61 |
| Creston | 288 | 245 | 192 | 64 | 36 |
| Beach | 243 | 223 | 198 | 25 | 17 |
| Rose City Park | 236 | 196 | 156 | 52 | 37 |
| Woodmere | 185 | 151 | 118 | 31 | 20 |
| Lewis | 93 | 76 | 54 | 53 | 16 |
| Peninsula | 83 | 64 | 53 | 13 | 15 |

Across all ten, 2,179 distinct small independents (1,093 food & drink, 510 retail, 306 personal service, 163 food retail, 107 automotive). Circles overlap (Irvington/Sabin, Woodmere/Marysville/Lewis), so per-school counts should not be added.

**Analysis / caveats**
- A one-mile circle in inner Portland takes in whole commercial corridors (Buckman: Hawthorne, Belmont, Burnside, Morrison; Sabin/Beach: Alberta, Mississippi). The counts measure how much small business sits near each school, not how much depends on it. No source in the archive estimates school-driven spending.
- The half-mile column is the better proxy for walk-by trade from school families and staff (Lewis: 53 of 76 sit on SE Woodstock Blvd within half a mile).
- OSM coverage is good for storefront food and retail in Portland but incomplete, especially for personal services and newer businesses; the lower counts around Peninsula and Lewis partly reflect fewer commercial streets, possibly also thinner mapping. Spot-check before quoting a single business.
- Chain detection is heuristic; check `brand` and `size_class` before quoting individual names.
