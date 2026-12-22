#!/usr/bin/env python3
"""Spielt eine Sicherung des Angel-Logbuchs zurück nach Firestore.

Die CSV-Sicherung lässt sich zwar in der App importieren, verliert dabei aber
Einträge, die sich denselben Duplikat-Schlüssel teilen (gleiche Minute, gleicher
Trip, gleiche Person). Dieses Skript schreibt stattdessen die JSON-Sicherung
zurück – mit den Original-IDs, also verlustfrei und wiederholbar.

Es legt Dokumente an bzw. überschreibt sie. Es löscht nie etwas.

  Probelauf (schreibt nichts):
    python3 werkzeuge/wiederherstellen.py ~/Documents/Urlaub/Schweden/Logs/angel-logbuch_vollstaendig_2026-12-21.json

  Tatsächlich zurückschreiben:
    python3 werkzeuge/wiederherstellen.py <datei.json> --schreiben
"""

import json, sys, getpass, urllib.request, urllib.error, argparse

KEY = "AIzaSyCoaeE2C1dILXd30ndHeUa0rkhQGVniUJM"
PROJ = "fish-ahoi"
EMAIL = "logbuch@fish-ahoi.firebaseapp.com"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROJ}/databases/(default)/documents"


def wrap(v):
    """Python-Wert -> getypter Firestore-Wert."""
    if v is None:
        return {"nullValue": None}
    if isinstance(v, bool):
        return {"booleanValue": v}
    if isinstance(v, int):
        return {"integerValue": str(v)}
    if isinstance(v, float):
        return {"doubleValue": v}
    if isinstance(v, list):
        return {"arrayValue": {"values": [wrap(x) for x in v]}}
    if isinstance(v, dict):
        return {"mapValue": {"fields": {k: wrap(x) for k, x in v.items()}}}
    return {"stringValue": str(v)}


def anmelden(passwort):
    req = urllib.request.Request(
        f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={KEY}",
        data=json.dumps({"email": EMAIL, "password": passwort,
                         "returnSecureToken": True}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["idToken"]
    except urllib.error.HTTPError as e:
        grund = json.load(e).get("error", {}).get("message", "?")
        sys.exit(f"Anmeldung fehlgeschlagen: {grund}")


def schreiben(coll, doc_id, felder, token):
    req = urllib.request.Request(
        f"{BASE}/{coll}/{doc_id}",
        data=json.dumps({"fields": {k: wrap(v) for k, v in felder.items()}}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + token},
        method="PATCH")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


def main():
    p = argparse.ArgumentParser()
    p.add_argument("sicherung", help="angel-logbuch_vollstaendig_*.json")
    p.add_argument("--schreiben", action="store_true",
                   help="tatsächlich schreiben statt nur zu zählen")
    args = p.parse_args()

    daten = json.load(open(args.sicherung, encoding="utf-8"))
    colls = daten.get("collections", daten)
    plan = {c: len(docs) for c, docs in colls.items()}
    print(f"Sicherung vom {daten.get('exportiert', '?')}")
    for c, n in plan.items():
        print(f"  {c}: {n}")

    if not args.schreiben:
        print("\nProbelauf – nichts geschrieben. Mit --schreiben wirklich zurückspielen.")
        return

    gesamt = sum(plan.values())
    if input(f"\n{gesamt} Dokumente nach Firestore schreiben? [tippe JA] ") != "JA":
        sys.exit("Abgebrochen.")

    token = anmelden(getpass.getpass(f"Zugangscode für {EMAIL}: "))
    fehler = 0
    for coll, docs in colls.items():
        for i, d in enumerate(docs, 1):
            felder = {k: v for k, v in d.items() if k != "_id"}
            doc_id = d.get("_id") or felder.get("id")
            if not doc_id:
                fehler += 1
                continue
            try:
                schreiben(coll, doc_id, felder, token)
            except Exception as e:
                fehler += 1
                print(f"  ! {coll}/{doc_id}: {e}")
            if i % 100 == 0:
                print(f"  {coll}: {i}/{len(docs)}")
        print(f"{coll}: fertig ({len(docs)})")
    print("Fehler:", fehler)


if __name__ == "__main__":
    main()
