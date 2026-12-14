from pathlib import Path
import io, json, zipfile
import pandas as pd
import requests

DEST = Path(r"C:\Dev\mhm311\data\externe")
UA = {"User-Agent": "Mozilla/5.0"}
URL = "https://data.source.coop/dataforcanada/d4c-datapkg-statistical/archive/statcan/geographic_attribute_file/2021_92-151_X.zip"

blob = requests.get(URL, headers=UA, timeout=600).content
z = zipfile.ZipFile(io.BytesIO(blob))
nom = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
df = pd.read_csv(z.open(nom), encoding="latin-1", low_memory=False)

df = df.rename(columns={
    "DAUID_ADIDU": "DAUID",
    "DBPOP2021_IDPOP2021": "population",
    "CSDNAME_SDRNOM": "csd",
    "DARPLAT_ADLAT": "lat",
    "DARPLONG_ADLONG": "lon",
    "CDNAME_DRNOM": "cd",
})
df = df[df["csd"].str.contains("Montr", na=False)]
da = (df.groupby(["DAUID", "lat", "lon"], as_index=False)
        .agg(population=("population", "sum")))
print(f"Montreal: {len(da)} aires, population {da['population'].sum():,.0f}")
da.to_csv(DEST / "pop_da_mtl.csv", index=False)

lim = json.loads((DEST / "limites_agglomeration.geojson").read_text(encoding="utf-8"))
mhm = next(f for f in lim["features"]
           if f["properties"].get("NOM") == "Mercier-Hochelaga-Maisonneuve")
coords = mhm["geometry"]["coordinates"]

def dans(pt, poly):
    x, y = pt
    dedans = False
    for anneau in poly:
        j = len(anneau) - 1
        for i in range(len(anneau)):
            xi, yi = anneau[i][0], anneau[i][1]
            xj, yj = anneau[j][0], anneau[j][1]
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                dedans = not dedans
            j = i
    return dedans

if mhm["geometry"]["type"] == "Polygon":
    coords = [coords]

masque = [any(dans((r.lon, r.lat), poly) for poly in coords)
          for r in da.itertuples()]
mhm_da = da[masque].copy()
mhm_da.to_csv(DEST / "pop_da_mhm.csv", index=False)
print(f"MHM: {len(mhm_da)} aires, population {mhm_da['population'].sum():,.0f}")
