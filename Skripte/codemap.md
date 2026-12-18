# Codemap: ReGa-Skripte

[Gesamtkarte](../codemap.md)

## Verantwortung

Die ReGa-HSS-Skripte verarbeiten Kalenderbuchungen, berechnen Schaltphasen,
steuern Thermostate und Schaltaktoren und sichern Betriebsinformationen.
Separate Initialisierungsskripte legen die benötigten Systemvariablen manuell an.

## Aufbau und Einstiegspunkte

| Quelle | Verantwortung und wichtige Schnittstellen |
| --- | --- |
| [HK-Skript 1_ChurchTools.hsc](HK-Skript%201_ChurchTools.hsc) | ChurchTools-Abruf mit `HK1-CT-Gemeindename`, `HK1-CT-Token`; veröffentlicht `HK1-Schaltliste` |
| [HK-Skript 2.hsc](HK-Skript%202.hsc) | Berechnet aus Kalender, Raumparametern und Temperaturen `HK2-Schaltliste` und optional `HK2-Schaltzeiten` |
| [HK-Skript 3.hsc](HK-Skript%203.hsc) | Verarbeitet Schaltliste und optional `HK4-Frostschutz`; schreibt Schaltbefehle und Raumstatus |
| [HK-Skript 4_Frostschutz.hsc](HK-Skript%204_Frostschutz.hsc) | Prüft HS-Temperaturquellen; schreibt nur Frostschutzbedarf, Alarm und eigenes Log |
| [HK-Außentemperatur-Open-Meteo.hsc](HK-Au%C3%9Fentemperatur-Open-Meteo.hsc) | Open-Meteo-Abruf anhand CCU-Geokoordinaten; schreibt Außentemperatur und optionale Zusatzwerte |
| [HK-Heizkurvenkontrolle.hsc](HK-Heizkurvenkontrolle.hsc) | Beobachtet Heizphasen; schreibt `HK-LogHeizkurvenkontrolle` und `HK-RäumeHeizkurvenkontrolle` |
| [HK-SystemProtokoll sichern.hsc](HK-SystemProtokoll%20sichern.hsc) | Archiviert Systemprotokoll auf konfiguriertem Datenträger; setzt bei erkannten Fehlern den Sicherungsalarm |

### Manuelle Initialisierung

| Quelle | Aufgabe |
| --- | --- |
| [HK-Init-Skript 1_ChurchTools.hsc](HK-Init-Skript%201_ChurchTools.hsc) | ChurchTools-Konfiguration; bei leerer Ressourcenliste auch Aufbau der Ressourcen-/Raumzuordnung |
| [HK-Init-Skript 2+3.hsc](HK-Init-Skript%202%2B3.hsc) | Gemeinsame Konfiguration und Übergabevariablen für Berechnung und Steuerung |
| [HK-Init-Skript 4_Frostschutz.hsc](HK-Init-Skript%204_Frostschutz.hsc) | `HK4-Frostschutz`, `HK-Alarm-Frostschutz`, `HK4-Log`, `HK4-Logging` |
| [HK-Init-Variablen Logging.hsc](HK-Init-Variablen%20Logging.hsc) | Logvariablen, Logging-Schalter und Heizkurven-Laufzustand |
| [HK-Init-Variablen Alarmmeldungen.hsc](HK-Init-Variablen%20Alarmmeldungen.hsc) | Standardalarme für Kalender, Außentemperatur, Temperaturabfrage und Protokollsicherung |

Diese Einrichtungspfade erhalten vorhandene Variablen; sie sind keine automatische
Migration bestehender Werte. Die HK4-Einrichtung erfolgt separat.

## Daten- und Kontrollfluss

```text
ChurchTools -> Skript 1 -> HK1-Schaltliste -> Skript 2 -> HK2-Schaltliste
HS-Sensoren -> Skript 4 -> HK4-Frostschutz -------------------> Skript 3
HK2-Schaltliste -------------------------------------------> Skript 3
Skript 3 -> Thermostate/Schaltaktoren + HKG-Raum-Status
Open-Meteo -> Außentemperaturskript -> HK2-Aussentemperatur -> Skript 2
Schaltliste + Raumtemperaturen -> Heizkurvenkontrolle -> Log/Laufzustand
CCU-Systemprotokoll -> Protokollsicherung -> Dateien -> Addon
```

Die Programme starten unabhängig voneinander auf der CCU. Skript 2 schaltet
keine Aktoren. Skript 3 ist innerhalb der regulären Steuerkette der einzige
Schreiber von Aktoren und Raumstatus. Wartungswerkzeuge sind davon getrennt.

Skript 4 verwendet die im Kopf konfigurierte Schwelle `fsGrenze` von 7 °C.
Gültige Nicht-0-Messwerte darunter erzeugen Bedarf; erreichte Schwelle oder
fehlender gültiger Messwert entfernen vorhandenen Bedarf.
Es gibt keinen automatischen Zeitablauf der Anforderungsliste.

**Code-/Dokumentationsabweichung:** Der Kopfkommentar von Skript 4 nennt
60 Minuten; die aktuelle Entwicklerdokumentation empfiehlt 30 Minuten.
Der tatsächliche Takt wird im CCU-Programm eingestellt, nicht vom Skript erzwungen.

## Schnittstellen und Datenverträge

- `HK1-R-Liste` und `HK2-HKG-Liste` sind positionsgekoppelt und müssen gleich
  viele Einträge in derselben Zuordnungsreihenfolge enthalten. Ein `+`-Raumverbund
  zählt als ein Eintrag und wird in einzelne Räume aufgelöst.
- `HK1-Schaltliste` enthält die Kalenderübergabe; `HK2-Schaltliste` die berechneten
  raumbezogenen Phasen mit `#` als Eintrags- und `;` als Feldtrenner.
- Raumwerte haben die Struktur
  `Status;Modus;Heiztyp;Wohlfühltemp[/Grundtemp];Vorheizzeit[*Faktor[*MindestMin]];VorzeitAus[;AktorOderSensor[;WeitereAktoren...]]`.
  Bei `HS` ist Feldindex 6 die Temperaturquelle, Schaltziele beginnen ab Index 7.
- `vrp` bezeichnet den konsistent einzustellenden Systemvariablenpräfix.
  Kalender-Sonderbefehle können über `HK1-Sonderbefehle-Sperren` gesperrt werden;
  diese Sperre ist im Gemeindebetrieb gesetzt.
- Das [Addon](../Addon/codemap.md) liest Systemvariablen und gesicherte Logs.
  [Tools](../Tools/codemap.md) bieten getrennte Diagnose und Wartung.

## Umfang

Andere Kalenderquellen und deren Initialisierungen sind vorhanden, werden
entsprechend den Projektregeln nicht analysiert. `HK-Test-*`, Readme-Dateien,
ausgelieferte Installer-Binärdateien und Addon-Archive sind keine kartierten
Kernquellen. Es wurden keine HSC-Inhalte verändert oder auf der CCU ausgeführt.

Vertiefung: [Entwicklerdokumentation](../docs/heizkalender/entwickler.md)
und [Skriptreferenz](../docs/skripte/readme.md).
