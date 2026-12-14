import pandas as pd, numpy as np, math
from pathlib import Path
OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")

def poisson_sf(k, mu):
    # P(X >= k) pour une loi de Poisson de moyenne mu
    if mu <= 0: return 1.0
    terme = math.exp(-mu)
    cumul = terme
    for i in range(1, int(k)):
        terme *= mu / i
        cumul += terme
    return max(0.0, 1.0 - cumul)

lat0 = np.radians(da.lat.mean())
da["x"] = np.radians(da.lon)*6371000*np.cos(lat0)
da["y"] = np.radians(da.lat)*6371000
R = 800.0
obs, exp, rr, pv = [], [], [], []
for _, r in da.iterrows():
    d2 = (da.x-r.x)**2 + (da.y-r.y)**2
    proches = da[(d2 <= R*R) & (d2 > 0) & (da.population > 0)]
    if len(proches) >= 3 and proches.population.sum() > 0:
        attendu = proches.social.sum() / proches.population.sum() * r.population
    else:
        attendu = np.nan
    obs.append(r.social); exp.append(attendu)
    rr.append(r.social/attendu if attendu and attendu > 0 else np.nan)
    pv.append(poisson_sf(r.social, attendu) if attendu and attendu > 0 else np.nan)

da["social_attendu"] = exp
da["rr_social"] = rr
da["p_value"] = pv
da = da.dropna(subset=["rr_social"])

res = da[da.social >= 5].sort_values("p_value")[
    ["DAUID","population","social","social_attendu","rr_social","p_value"]]
res.head(20).round(3).to_csv(OUT / "mhm_priorites_social.csv", index=False)
print("Aires avec exces significatif (p<0.05 et RR>1.5):",
      int(((da.p_value < 0.05) & (da.rr_social > 1.5)).sum()))
print(res.head(12).round(3).to_string(index=False))
