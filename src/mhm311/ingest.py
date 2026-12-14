from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import duckdb
import requests

RACINE = Path(__file__).resolve().parents[2]
CFG = tomllib.loads((RACINE / "config.toml").read_text(encoding="utf-8"))

URL = ("https://donnees.montreal.ca/dataset/5866f832-676d-4b07-be6a-e99c21eb17e4/"
       "resource/2cfa0e06-9be4-49a6-b7f1-ee9f2363a872/download/requetes311.csv")
ENTETES = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

CSV = RACINE / "data" / "raw" / "requetes311.csv"
PARQUET = RACINE / CFG["donnees"]["parquet"]
PART = CSV.with_suffix(".csv.part")


def taille_distante() -> int:
    r = requests.head(URL, headers=ENTETES, allow_redirects=True, timeout=60)
    r.raise_for_status()
    return int(r.headers["Content-Length"])


def telecharger() -> Path:
    CSV.parent.mkdir(parents=True, exist_ok=True)
    attendu = taille_distante()

    if CSV.exists() and CSV.stat().st_size == attendu:
        print(f"Fichier deja complet : {attendu} octets")
        return CSV

    pos = PART.stat().st_size if PART.exists() else 0
    entetes = dict(ENTETES)
    if pos:
        entetes["Range"] = f"bytes={pos}-"
        print(f"Reprise a {pos} octets")

    with requests.get(URL, headers=entetes, stream=True, timeout=60) as r:
        if r.status_code == 416:
            PART.replace(CSV)
            return CSV
        r.raise_for_status()
        mode = "ab" if pos and r.status_code == 206 else "wb"
        if mode == "wb":
            pos = 0
        with open(PART, mode) as f:
            for bloc in r.iter_content(4 * 1024 * 1024):
                f.write(bloc)
                pos += len(bloc)
                if pos % (100 * 1024 * 1024) < 4 * 1024 * 1024:
                    print(f"  {pos / 1e6:,.0f} Mo", flush=True)

    recu = PART.stat().st_size
    if recu != attendu:
        sys.exit(f"Taille incorrecte : {recu} recus, {attendu} attendus")

    PART.replace(CSV)
    print(f"Telechargement complet : {recu} octets")
    return CSV


def convertir() -> Path:
    PARQUET.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"""
        COPY (
            SELECT * FROM read_csv_auto('{CSV.as_posix()}', all_varchar=true)
        ) TO '{PARQUET.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
    """)
    con.close()
    n = PARQUET.stat().st_size / 1e6
    print(f"Parquet ecrit : {n:,.0f} Mo")
    return PARQUET


if __name__ == "__main__":
    telecharger()
    convertir()
