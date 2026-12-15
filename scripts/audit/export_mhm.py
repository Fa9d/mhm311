import pandas as pd
df = pd.read_parquet(r'data\processed\requetes311.parquet')
sub = df[df['ARRONDISSEMENT'].astype(str).str.contains('Mercier', na=False)]
sub.to_csv('export_mhm.csv', index=False, encoding='utf-8-sig')
print(len(sub), 'lignes exportees')
