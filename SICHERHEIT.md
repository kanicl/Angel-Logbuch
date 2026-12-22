# Datenbank absichern

## Wie es vorher war

Die App meldete sich bei Firestore **anonym** an, und die Regeln ließen jeden
anonymen Besucher alles lesen und schreiben. Die Firebase-Zugangsdaten müssen
im `index.html` stehen, und dieses Repo ist öffentlich mit aktiven GitHub Pages
— die Datenbank war damit für jeden offen, der die Adresse kennt. Nachgeprüft:
mit einer frisch aufgesetzten Firebase-Instanz ließ sich der komplette Bestand
ohne Weiteres auslesen.

Der Code `valle` lag rein im Browser und hat nur die Oberfläche verdeckt, nie
die Daten.

## Wie es jetzt ist

Ein gemeinsames Familienkonto mit E-Mail und Passwort:

- **Kennung:** `logbuch@fish-ahoi.firebaseapp.com` (kein Geheimnis, steht im Code)
- **Passwort:** der Zugangscode, den ihr auf dem Sperrbildschirm eingebt.
  Er steht **nirgends** im Code und ist nur euch bekannt.

Die Regeln in `firestore.rules` lassen ausschließlich dieses Konto durch.
Anonyme Zugriffe laufen ins Leere.

## Einrichten – in dieser Reihenfolge

Die Reihenfolge ist wichtig: so ist niemand zwischendurch ausgesperrt.

### 1. Anmeldeverfahren aktivieren und Konto anlegen

Firebase-Konsole → Projekt `fish-ahoi` → **Authentication**

1. Reiter **Sign-in method** → **E-Mail/Passwort** → aktivieren → speichern.
   (Ohne diesen Schritt meldet die App „Anmeldung in Firebase noch nicht
   eingerichtet".)
2. Reiter **Users** → **Add user**
   - E-Mail: `logbuch@fish-ahoi.firebaseapp.com`
   - Passwort: euer neuer Zugangscode, **mindestens 6 Zeichen**
     (`valle` ist mit 5 zu kurz, Firebase nimmt es nicht an)

Das Passwort ist ab jetzt der einzige Schlüssel zu sechs Jahren Daten. Nehmt
etwas, das ihr euch merkt, aber nicht in einem Gruppenchat steht.

### 2. Neue App-Version ausspielen

```bash
git push
```

GitHub Pages braucht ein bis zwei Minuten.

### 3. Alle Geräte einmal anmelden

Auf jedem Handy die App öffnen und **neu laden**, damit die alte Version aus
dem Cache verschwindet (bei einem Icon auf dem Homescreen: schließen und neu
öffnen; iOS hält Seiten hartnäckig — notfalls einmal in Safari öffnen).

Dann den neuen Zugangscode eingeben. Die Anmeldung bleibt auf dem Gerät
gespeichert, das ist also einmalig pro Handy.

**Der erste Zugang auf einem Gerät braucht Internet.** Danach läuft alles
offline weiter wie bisher. Macht das also zu Hause, nicht erst am See.

Prüfen: öffnen sich Trips, Köder und Statistik wie gewohnt? Erst wenn das auf
allen Geräten klappt, weiter zu Schritt 4.

### 4. Regeln scharf schalten

Firebase-Konsole → **Firestore Database** → Reiter **Regeln** → Inhalt von
[`firestore.rules`](firestore.rules) einfügen → **Veröffentlichen**.

Ab jetzt kommt niemand mehr ohne den Code an die Daten.

### 5. Aufräumen (optional)

Authentication → Sign-in method → **Anonym** deaktivieren, und unter Users die
angesammelten anonymen Konten löschen. Die Regeln sperren sie ohnehin schon aus.

## Sicherungen

Liegen bewusst **außerhalb dieses Repos**, weil es öffentlich ist — ein Export
hier drin würde eure Namen und die GPS-Punkte eurer Stellen im Netz
veröffentlichen:

    ~/Documents/Urlaub/Schweden/Logs/
      angel-logbuch_2026-12-21.csv                  (266 KB, in der App importierbar)
      angel-logbuch_vollstaendig_2026-12-21.json    (2,1 MB, verlustfrei, mit IDs)

Die CSV geht den normalen Import-Weg der App, verliert dabei aber 71 der 1.624
Einträge: der Duplikat-Schlüssel ist (Zeitpunkt, Typ, Trip, Person, Art, Farbe),
und zwei Tiefenmessungen in derselben Minute sehen darunter gleich aus. Für eine
echte Wiederherstellung deshalb die JSON nehmen:

```bash
python3 werkzeuge/wiederherstellen.py ~/Documents/Urlaub/Schweden/Logs/angel-logbuch_vollstaendig_2026-12-21.json
```

Ohne `--schreiben` ist das ein Probelauf. Das Skript legt an und überschreibt,
es löscht nie.

Eine Kopie gehört an einen zweiten Ort — iCloud Drive reicht.

## Was damit nicht gelöst ist

Die Regeln können **kein Massenlöschen verhindern**. Firestore kann nicht
begrenzen, wie viele Dokumente ein berechtigter Zugriff auf einmal anfasst, und
die App braucht das Löschrecht für „Trip löschen". Wer den Code hat, kann alles
löschen. Dagegen hilft nur die Sicherung — zieht nach jeder Saison eine neue.

Geht das Passwort verloren oder gerät es in falsche Hände: in der Konsole unter
Authentication → Users ändern. Alle Geräte müssen sich dann neu anmelden.
