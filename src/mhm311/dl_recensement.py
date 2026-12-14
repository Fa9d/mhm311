import requests
UA = {"User-Agent": "Mozilla/5.0"}
slug = "2628b421-db80-45ff-aad1-e3782a947c6a"
r = requests.get(f"https://donnees.montreal.ca/api/3/action/package_show?id={slug}", headers=UA, timeout=30)
data = r.json().get("result", {})
print("Paquet:", data.get("title"))
for res in data.get("resources", []):
    print(f"[{res.get('format')}] {res.get('name')}")
    print("   ", res.get('url'))
