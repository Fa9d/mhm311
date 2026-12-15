import pandas as pd
pd.set_option('display.width',200)
df = pd.read_parquet(r'data\processed\requetes311.parquet')
print('Colonnes :', list(df.columns))
print('Lignes totales :', len(df))
# adapter les noms si besoin
for c in ('ARRONDISSEMENT','arrondissement','Arrondissement'):
    if c in df.columns: ac=c; break
print('Valeurs arrondissement contenant MHM :', [v for v in df[ac].dropna().unique() if 'Mercier' in str(v)][:3] if 'ac' in dir() else 'colonne non trouvee')
