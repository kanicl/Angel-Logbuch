# Angel-Logbuch

Feldjournal für unsere Angelurlaube am Rusken (Småland). Fänge, Köder, Tiefen
und Wetter werden am Wasser erfasst, zwischen den Geräten synchronisiert und
über die Jahre ausgewertet. Der Zugang ist nur mit dem Familien-Zugangscode
möglich.

## Funktionen

| Bereich | Inhalt |
|---|---|
| **Trip** | Angler und Köder wählen, Schleppen oder Werfen, Biss, Fang und Köderwechsel erfassen, Wassertiefe loggen. Beim Schleppen wird alle 5 Minuten automatisch ein Punkt gespeichert. |
| **Köder** | Köderkiste mit Fotos, gruppiert in Gummifische und Wobbler. |
| **History** | Alle Trips mit Details, CSV-Export und -Import. |
| **Seekarte** | Routen nach Fangerfolg, Heatmap, Tiefenkarte, eigener Standort, Wegpunkte mit Peilung. Kartenkacheln lassen sich für unterwegs speichern. |
| **Statistik** | Jahresvergleich seit 2021, pro Saison Rekorde, Arten, Größen, Tiefen, Köder, Fangkalender und Beißzeiten. |

Mehrere Boote können gleichzeitig je einen eigenen Trip führen.

## Aufbau

Eine einzige Datei ohne Build-Schritt.

```
index.html          die komplette App (HTML, CSS, JavaScript)
karten/             georeferenzierte Tiefenkarte (WebP + Kartengrenzen)
firestore.rules     Zugriffsregeln der Datenbank
werkzeuge/          Wiederherstellung aus einer Sicherung
```

- **Daten:** Firebase Firestore (`entries`, `baits`, `waypoints`), Anmeldung mit
  E-Mail und Passwort
- **Karte:** Leaflet mit OpenStreetMap-Kacheln
- **Wetter:** Open-Meteo
- **Diagramme:** selbst gezeichnetes SVG

Die Summen 2021 bis Anfang August 2026 stammen aus einer früher geführten
Excel-Liste und stehen als `ARCHIVE` in `index.html`.

## Lokal starten

```bash
python3 -m http.server 8743
```

Dann `http://localhost:8743` öffnen. Die App greift auch lokal auf die echte
Datenbank zu: Testeinträge landen also im Logbuch.

## Veröffentlichen

Jeder Push auf `main` wird über GitHub Pages ausgeliefert. Das Repo ist
öffentlich, deshalb gehören weder Zugangscode noch Datenexporte hinein.

Änderungen an `firestore.rules` wirken erst, wenn sie in der Firebase-Konsole
unter *Firestore Database → Regeln* veröffentlicht werden.

## Offline

Erfasste Einträge werden auf dem Gerät zwischengespeichert und synchronisiert,
sobald wieder Netz da ist. Die erste Anmeldung braucht Internet. Die App hat
keinen Service Worker, sie sollte also mit Netz geöffnet werden, bevor es aufs
Wasser geht.

## Sicherung und Wiederherstellung

Der CSV-Export in der History eignet sich zum Ansehen und Weiterverarbeiten,
fasst beim erneuten Import aber Einträge derselben Minute zusammen. Verlustfrei
ist eine JSON-Sicherung mit Dokument-IDs:

```bash
python3 werkzeuge/wiederherstellen.py <sicherung.json>              # Probelauf
python3 werkzeuge/wiederherstellen.py <sicherung.json> --schreiben  # zurückspielen
```

Das Skript legt an und überschreibt, es löscht nie. Sicherungen außerhalb des
Repos aufbewahren.
