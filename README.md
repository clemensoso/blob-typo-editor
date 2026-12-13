# Blob Typo Editor

Ein kleines Werkzeug für typografische Blob-Grafiken. Jeder Name sitzt auf einer leicht gedrehten, abgerundeten Fläche, und alle Flächen verschmelzen zu einer organischen Form mit weichen Übergängen. Entstanden für den Kalender des Kurses Typo II an der SRH Berlin.

## Editor im Browser

`index.html` im Browser öffnen, mehr braucht es nicht. Die Seite funktioniert auch offline, weil die Geometrie-Bibliothek (Clipper) direkt in der Datei steckt.

Mit den Schiebereglern lassen sich Schriftgröße, Zeilenabstand, Neigung, Versatz, Rundungen und die kleinen Trennstriche live einstellen. Die Namen können einer geraden Linie, einer S-Kurve, einer Welle, einem Bogen, einem Kreis, einer Spirale oder einem eigenen SVG-Pfad folgen. Dabei gibt es zwei Anordnungen: gestapelt, mit dem Pfad als Wirbelsäule, oder fließend, mit den Namen hintereinander entlang des Pfads. „Neu würfeln“ ändert nur die zufällige Anordnung, „Alles zufällig“ würfelt auch die Einstellungen neu.

Das Ergebnis lässt sich als SVG kopieren und in Illustrator mit Cmd+V einfügen oder als Datei herunterladen. Der Text bleibt dabei editierbar in Basically A Mono. Dafür muss die Schrift auf dem Rechner installiert sein (die Dateien liegen in `fonts/`).

## Python-Skript

`blobstack.py` erzeugt dieselbe Grafik (gestapelt auf gerader Linie) als reines Vektor-SVG mit Schrift in Pfaden. Es braucht `shapely` und `fonttools` und nutzt die Schrift aus `fonts/`.

```bash
python3 -m venv venv
./venv/bin/pip install shapely fonttools
./venv/bin/python blobstack.py 7
```

Die Zahl am Ende ist der Seed. Die Einstellungen stehen als Konstanten oben im Skript. Beispielausgaben liegen in `examples/`.

## Schrift

[Basically A Mono](https://experi.mentallydesigned.com/type/) von Mental Design, SIL Open Font License 1.1, siehe `fonts/OFL.txt`.
