# Codemap: Addon-Webquellen

[Übergeordnete Karte](../codemap.md)

## Verantwortung

Dieses Verzeichnis enthält die lesenden HTTP-Endpunkte, gemeinsame
Alarm-/Hinweisausgabe und ergänzende Browserlogik.

## Aufbau und Einstiegspunkte

| Quelle | Aufgabe und technische Anker |
| --- | --- |
| [index.cgi](index.cgi) | Raumübersicht; `parse_hk2_ts`, `entries_for_room`, `frost_requested`, `lookup_isttemp` |
| [hkkurve.cgi](hkkurve.cgi) | Heizkurven-Loganzeige und Filter; `ereignis_class`, `to_ascii`, `log_raumname` |
| [hkrechner.cgi](hkrechner.cgi) | Rechnerseite mit ReGa-Vorbelegung; `raum_label` |
| [hkconfig.cgi](hkconfig.cgi) | Lesende Grundeinstellungen; `bool_label`, `format_modus`, `split_section` |
| [hklog.cgi](hklog.cgi) | Auswahl und Anzeige archivierter HK-Logs |
| [hklogdownload.cgi](hklogdownload.cgi) | Logdownload mit Prüfung erlaubter Pfade |
| [syslog.cgi](syslog.cgi) | Anzeige des Systemprotokolls |
| [sysvars.cgi](sysvars.cgi) | Systemvariablen und Dokumentationslinks; `lookup_doc_url`, `render_hk2schaltliste`, `render_frostliste`, `render_room_table` |
| [update_check.cgi](update_check.cgi) | Versionsabruf und Weiterleitung zum Update |

Die sieben HTML-Seiten binden [hkalerts.tcl](hkalerts.tcl) ein und rufen
`hk_alerts_render` nach der Navigation auf. Download und Versionsabruf
erzeugen keinen solchen HTML-Warnblock.

## Daten- und Kontrollfluss

- ReGa-basierte Seiten laden `tclrega.so`, lesen Systemvariablen und werten
  `STDOUT` mit `extract_stdout` beziehungsweise der entsprechenden Hilfsfunktion
  aus. Verschachtelte Klammern werden mit Tiefenzählung behandelt.
- `index.cgi` ordnet `HK2-Schaltliste` vollständigen Raumvariablennamen zu.
  Passende `HK4-Frostschutz`-Anforderungen ergänzen ein Warnsymbol, keine Buchung.
- Logansichten lesen Dateien; `hklog.cgi` und `syslog.cgi` benötigen für ihre
  eigentliche Logquelle keine ReGa-Abfrage. Die gemeinsame Alarmanzeige kann
  zusätzlich eine lesende ReGa-Abfrage ausführen.
- [hkalerts-data.tcl](hkalerts-data.tcl) implementiert `hk_alerts_read` und
  `hk_alerts_decode`: Präfixauswahl und gesetzte Alarmvariablen werden gelesen,
  markierte Protokollfelder geprüft, dekodiert und sortiert.
- `hkalerts.tcl` maskiert Namen und Meldungen und rendert Warnboxen.
  `hk_note_html` verarbeitet Rohtext, `hk_note_trusted_html` nur vertrauenswürdig
  vorformatiertes HTML. Alarmquittierung gehört nicht zur Oberfläche.
- [hkrechner.js](hkrechner.js) übernimmt mit `parseKurve`, `linearInterpolate`,
  `validateFields`, `berechnen` und den `zeichne*`-Funktionen Rechnung und
  Canvas-Darstellung im Browser.
- [index.js](index.js) steuert das gemeinsame Auf-/Zuklappen von Termindetails.

## Schnittstellen

Die ReGa-Ansicht berücksichtigt die unpräfigierte Auswahlvariable
`HK-Addon-Prefix` und entsprechend präfigierte Heizkalendervariablen.
Der Alarmreader berücksichtigt zusätzlich gesetzte `WatchDog:`-Systemalarme.
Logdateipfade und Filter sind seitenabhängig; externe Werte werden vor
HTML-Ausgabe maskiert. Die CGI-Ausgabe verwendet die bestehende
ISO-8859-1-Verarbeitung, nicht eine pauschale UTF-8-Umstellung.

[heizkalender.css](heizkalender.css) liefert gemeinsame Stile;
[hkrechner.css](hkrechner.css) ergänzt den Rechner. PNGs, Favicons und
[site.webmanifest](site.webmanifest) liefern statische Browserressourcen.

Vertiefung: [Entwicklerdokumentation](../../../../docs/addon/entwickler.md)
und [Entwicklungsstandards](../../../../docs/addon/development-standards.md).
