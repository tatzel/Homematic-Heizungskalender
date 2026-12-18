# Codemap: Heizkalender

## Verantwortung

Der Heizkalender verarbeitet Kalenderbuchungen auf einer CCU3 beziehungsweise
OpenCCU, berechnet Heiz- und Schaltzeiten und steuert Thermostate und Schaltaktoren.
Das optionale Addon stellt Konfiguration, Status und Protokolle lesend dar.

Diese Karte umfasst ausschließlich `Addon/`, `Skripte/` und `Tools/`.
Der Windows-Installer wird nicht kartiert. Für die Kalenderverarbeitung wird
entsprechend den Projektregeln nur ChurchTools untersucht; die anderen
Kalenderquellen und ihre besonderen Initialisierungen bleiben außerhalb des Umfangs.
Tests, Dokumentation, Paketdateien und Binärdateien sind keine kartierten Kernquellen.

## Verzeichnisübersicht

| Verzeichnis | Verantwortung | Teilkarte |
| --- | --- | --- |
| `Addon/` | Paketbau und lesende Weboberfläche | [Addon](Addon/codemap.md) |
| `Addon/src/` | Paketinhalt, Version und Installation | [Paketquellen](Addon/src/codemap.md) |
| `Addon/src/rc.d/` | Lebenszyklus des installierten Addons | [Lebenszyklus](Addon/src/rc.d/codemap.md) |
| `Addon/src/heizkalender/` | Webanwendung im Paket | [Webanwendung](Addon/src/heizkalender/codemap.md) |
| `Addon/src/heizkalender/www/` | Tcl-CGIs, gemeinsame Alarmanzeige und Browserlogik | [Webquellen](Addon/src/heizkalender/www/codemap.md) |
| `Skripte/` | Kalender, Schaltzeiten, Steuerung und Initialisierung | [ReGa-Skripte](Skripte/codemap.md) |
| `Tools/` | Manuelle Einrichtung und CCU-Wartung | [Werkzeuge](Tools/codemap.md) |
| `Tools/Debug+Test/` | Diagnose, gezielte Wartung und RRD-Export | [Diagnosewerkzeuge](Tools/Debug+Test/codemap.md) |

## Aufbau

- ReGa-HSS-Skripte werden durch separat eingerichtete CCU-Programme gestartet.
  Sie tauschen ihre Ergebnisse über Systemvariablen aus, nicht durch direkte
  gegenseitige Funktionsaufrufe.
- Die Weboberfläche verwendet Tcl-CGIs und `tclrega.so` für lesende ReGa-Abfragen.
  JavaScript ergänzt den Rechner und das Aufklappen von Termindetails.
- Shellskripte bauen und installieren das Addon. Es gibt keinen eigenen
  Heizkalender-Daemon.
- Werkzeuge sind eigenständige manuell ausgeführte Skripte. Ihre Schreibwirkungen
  sind von der regulären Heizungssteuerung zu unterscheiden.

## Daten- und Kontrollfluss

```text
ChurchTools -> Skript 1 -> HK1-Schaltliste
HK1-Schaltliste + Raumparameter + Außentemperatur -> Skript 2 -> HK2-Schaltliste
HS-Temperaturquellen -> Skript 4 -> HK4-Frostschutz
HK2-Schaltliste + HK4-Frostschutz -> Skript 3 -> Thermostate/Schaltaktoren/Raumstatus
Open-Meteo -> Außentemperaturskript -> HK2-Aussentemperatur
Systemvariablen + Logdateien -> Addon-CGIs -> Browser
```

Skript 1 läuft üblicherweise alle 30 Minuten, Skript 2 und 3 alle 5 Minuten,
Skript 4 bei separater Einrichtung alle 30 Minuten und der Wetterabruf stündlich.
Diese Zeitsteuerung ist keine im Quelltext garantierte Aufrufreihenfolge.

## Schnittstellen und Orientierung

- `HK1-*`, `HK2-*`, `HK3-*`, `HK4-*` und `HKG-Raum-*` bilden die gemeinsamen
  Datenverträge. `HK1-R-Liste` und `HK2-HKG-Liste` sind positionsbasiert gekoppelt.
- `HK4-Frostschutz` enthält Anforderungen für HS-Räume. Nur Skript 3 setzt im
  regulären Ablauf Schaltbefehle und Raumstatus; Skript 4 schreibt Bedarf, Alarm
  und sein eigenes Log.
- Ein Installationspräfix wird bei Systemvariablen und Raumreferenzen berücksichtigt.
  Das Addon wählt seine lesende Ansicht über die unpräfigierte Variable
  `HK-Addon-Prefix`.
- Projektregeln und verbindliche Umfangsentscheidungen: `AGENTS.md`.
- Vertiefende Dokumentation: [Heizkalender](docs/heizkalender/entwickler.md),
  [Addon](docs/addon/entwickler.md), [Werkzeuge](docs/tools/readme.md).

## Änderungserkennung

Die standardmäßige Zustandsdatei [`.slim/codemap.json`](.slim/codemap.json)
speichert Auswahlmuster sowie Datei- und Verzeichnishashes der Kernquellen.
Die Auswahl ist auf die drei beauftragten Verzeichnisse begrenzt und schließt
die oben genannten Test- und Kalenderquellen aus.

Das unveränderte Standardwerkzeug des Codemap-Skills liegt für lokale Aufrufe
unter `build/codemap.mjs` (Paket `oh-my-opencode-slim`, Version `3.0.9`):

```sh
node build/codemap.mjs changes --root .
```

Bei Änderungen zuerst die betroffenen Teilkarten und diese Übersicht abgleichen,
anschließend den Zustand fortschreiben:

```sh
node build/codemap.mjs update --root .
```
