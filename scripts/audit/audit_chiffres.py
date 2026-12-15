import pandas as pd, re
df = pd.read_parquet(r'data\processed\requetes311.parquet')
MH = 'Mercier - Hochelaga-Maisonneuve'
mh = df[df['ARRONDISSEMENT'] == MH]
geo = df['LOC_LAT'].notna() & df['LOC_LONG'].notna()
print('TOTAL lignes:', len(df), '| MHM:', len(mh))
print('Localisees Montreal:', int(geo.sum()), '| MHM:', int((geo & (df['ARRONDISSEMENT']==MH)).sum()))
print('Part MHM / localisees: %.2f %%' % (100*(geo & (df['ARRONDISSEMENT']==MH)).sum()/geo.sum()))
print('\n--- Top 15 NATURE a MHM ---')
print(mh['NATURE'].value_counts().head(15).to_string())
pat = r'(?i)d.p.t|encombrant|ordure|propret'
sel = mh[mh['NATURE'].astype(str).str.contains(pat, na=False)]
print('\nDepots (regex):', len(sel), '| geolocalises:', int((sel['LOC_LAT'].notna()).sum()))
g = sel[sel['LOC_LAT'].notna()].copy()
g['pt'] = g['LOC_LAT'].round(6).astype(str) + ',' + g['LOC_LONG'].round(6).astype(str)
vc = g['pt'].value_counts()
print('Points distincts:', len(vc), '| total demandes:', int(vc.sum()))
for k in (3,5,10):
    n = (vc >= k).sum(); print(f'  >= {k}: {n} points, {vc[vc>=k].sum()} demandes ({100*vc[vc>=k].sum()/vc.sum():.1f} %)')
print('\nTop 10 points:')
top = g.groupby('pt').agg(n=('ID_UNIQUE','count'), rue=('RUE','first')).sort_values('n', ascending=False).head(10)
print(top.to_string())
print('\n--- Categories du fichier pheno ---')
try:
    import sys; sys.path.insert(0, r'src')
    from mhm311 import phenomenes
    print([x for x in dir(phenomenes) if not x.startswith('_')][:40])
except Exception as e:
    print('import impossible:', e)
