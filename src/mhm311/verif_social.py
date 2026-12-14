import pandas as pd, numpy as np
from pathlib import Path
OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")

li = da.loc[da.DAUID == 24660103].iloc[0]
print("Aire 24660103")
print(f"  population: {li.population:.0f}")
print(f"  social: {li.social:.0f}")
print(f"  taux social: {li.taux_social_1000:.1f} pour 1000")

proches = da[(da.DAUID != 24660103) & (da.population > 100)]
print(f"\nPopulation mediane des aires retenues: {proches.population.median():.0f}")
print(f"Taux social median: {proches.taux_social_1000.median():.1f}")
print("\nVoisines avec un taux social eleve:")
print(da.nlargest(8, "taux_social_1000")[["DAUID","population","social","taux_social_1000"]].round(1).to_string(index=False))
