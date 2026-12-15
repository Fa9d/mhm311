import sys, pandas as pd
sys.path.insert(0, r'src')
from mhm311 import phenomenes as ph
print('--- CATEGORIES ---')
for k,v in ph.CATEGORIES.items():
    print(k, '->', len(v), 'valeur(s):', v[:6])
MH='Mercier - Hochelaga-Maisonneuve'
df = pd.read_parquet(r'data\processed\requetes311.parquet')
mh = df[df['ARRONDISSEMENT']==MH]
cle = [k for k in ph.CATEGORIES if 'propret' in k.lower() or 'depot' in k.lower()][0]
vals = ph.CATEGORIES[cle]
sel = mh[mh['ACTI_NOM'].isin(vals) & mh['LOC_LAT'].notna()].copy()
print('\nCategorie:', cle, '| demandes geolocalisees MHM:', len(sel))
sel['pt'] = sel['LOC_LAT'].round(6).astype(str)+','+sel['LOC_LONG'].round(6).astype(str)
vc = sel['pt'].value_counts()
print('Points distincts:', len(vc), '| total:', int(vc.sum()))
for k in (5,):
    print(f'  >= {k}: {(vc>=k).sum()} points = {100*vc[vc>=k].sum()/vc.sum():.1f} % du volume')
print('\nTop 12 points (coordonnees + rue):')
t = sel.groupby('pt').agg(n=('ID_UNIQUE','count'), rue=('RUE','first')).sort_values('n',ascending=False).head(12)
print(t.to_string())
print('\n--- Ecart avec la carte : 229 secteurs, 17794 demandes ---')
print('Moyenne par secteur si 229:', round(17794/229,1))
