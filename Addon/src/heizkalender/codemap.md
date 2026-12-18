# Codemap: Addon-Webanwendung

[Übergeordnete Karte](../codemap.md) | [Webquellen](www/codemap.md)

## Verantwortung

Dieses Verzeichnis bündelt die Webanwendung im Addon-Paket.
Die ausführbaren Endpunkte und ihre Hilfsdateien liegen vollständig unter `www/`.

## Aufbau

[www/codemap.md](www/codemap.md) kartiert Tcl-CGIs, gemeinsame Alarmmodule,
JavaScript und Stylesheets. Logos, Favicons und Webmanifest sind statische
Abhängigkeiten und keine eigene Verarbeitungsschicht.

## Daten- und Kontrollfluss

HTTP-Anfragen starten einzelne CGIs. Diese lesen ReGa-Systemvariablen,
Heizlogs oder das Systemprotokoll und geben HTML beziehungsweise Downloads aus.
Der Rechner übernimmt serverseitige Vorbelegungen und rechnet anschließend
mit JavaScript im Browser. Ein eigener Hintergrundprozess ist nicht vorhanden.

## Schnittstellen

Zielumgebung ist CCU3/OpenCCU mit Tcl 8.2.3 und `tclrega.so`.
Die HTTP-Dateien werden durch den installierten Web-Symlink unter
`/addons/heizkalender/` verfügbar. Die bestehenden CGIs prüfen selbst keine
Sitzung; Webserver- und Netzwerkschutz sind davon getrennt.
