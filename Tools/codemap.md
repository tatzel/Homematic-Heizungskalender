# Codemap: Werkzeuge

[Gesamtkarte](../codemap.md) | [Diagnose und Wartung](Debug+Test/codemap.md)

## Verantwortung

Diese eigenständigen ReGa-Skripte ergänzen Einrichtung, Betrieb und Wartung.
Sie gehören nicht zur automatischen Verarbeitungskette von Skript 1 bis 4.
Mehrere Werkzeuge schreiben auf die CCU oder lösen Geräte-/Systemaktionen aus.

## Aufbau und Einstiegspunkte

| Quelle | Wirkung und Konfiguration |
| --- | --- |
| [Tool-Init-Variablen.hsc](Tool-Init-Variablen.hsc) | Legt fehlende optionale Toolvariablen an, erhält bestehende Werte |
| [Tool-Reboot.hsc](Tool-Reboot.hsc) | Durch aktives `quit` gesperrt; nach bewusster Freigabe Logmarkierungen, Programmausführung, `system.Save` und verzögerter Neustart |
| [Tool-Nach dem Reboot.hsc](Tool-Nach%20dem%20Reboot.hsc) | Schreibt Reboot-Markierungen und startet konfigurierte CCU-Programme |
| [Tool-Heizgruppen Modus zurücksetzen.hsc](Tool-Heizgruppen%20Modus%20zur%C3%BCcksetzen.hsc) | Setzt `CONTROL_MODE` ausgewählter Heizgruppen anhand `RaumListe` beziehungsweise optionaler Toolvariable |
| [Tool-Gestörte Kommunikation beheben.hsc](Tool-Gest%C3%B6rte%20Kommunikation%20beheben.hsc) | Liest `UNREACH`/`CONFIG_PENDING`, löst begrenzte Kanalstatusabrufe aus und protokolliert optional |
| [Tool-Servicemeldungen automatisch bestätigen.hsc](Tool-Servicemeldungen%20automatisch%20best%C3%A4tigen.hsc) | Bearbeitet `STICKY_UNREACH`-Servicemeldungen, mit optionalem HK-Logging |
| [Tool-Uptime loggen.hsc](Tool-Uptime%20loggen.hsc) | Ruft `uptime` auf, gibt Ausgabe aus und schreibt optional `HK-Log` |
| [Tool-WakeOnLAN BeamerPC.hsc](Tool-WakeOnLAN%20BeamerPC.hsc) | Sendet Wake-on-LAN über `/usr/sbin/ether-wake` an konfigurierte Geräte |
| [Tool-CloudMatic Diagramm Daten sichern.hsc](Tool-CloudMatic%20Diagramm%20Daten%20sichern.hsc) | Liest CloudMatic-Diagrammdaten, schreibt Archivdateien und entfernt alte Dateien entsprechend Aufbewahrung |
| [HK2-HKK-Zieltemperatur-anlegen.hsc](HK2-HKK-Zieltemperatur-anlegen.hsc) | Löscht eine vorhandene Zielvariable und legt sie mit konfiguriertem Wert neu an |

## Daten- und Kontrollfluss

Initialisierung stellt optionale Programmlisten bereit. Neustartwerkzeuge
lesen `Tool-Reboot` beziehungsweise `Tool-Nach-dem-Reboot`, wenn keine feste
Liste vorgegeben ist, und starten gefundene Programme über `ProgramExecute`.
Der Aufruf des Nach-Reboot-Werkzeugs muss separat als CCU-Programm eingerichtet sein.

Das Heizgruppenwerkzeug bevorzugt eine feste `RaumListe` gegenüber der
Toolvariable; Einzelzuordnungen haben Vorrang vor Wildcard und `automode`.
Das Kommunikationswerkzeug begrenzt Kanalabrufe je Lauf auf fünf für
`UNREACH` und getrennt fünf für `CONFIG_PENDING`; ein Abruf ist keine
Bestätigung einer erfolgreichen Konfigurationsübertragung.

## Schnittstellen

Werkzeuge greifen direkt auf ReGa-Objekte, Systemvariablen, CCU-Programme
und Shellbefehle zu. `vrp`, Programmnamen, Gerätelisten und Datenträgerpfade
werden je Skript konfiguriert. Logausgaben verwenden vorhandene
`HK-Log`/`HK-Logging`-Variablen, soweit im jeweiligen Werkzeug vorgesehen.

[Debug+Test/codemap.md](Debug+Test/codemap.md) enthält die ergänzenden
Diagnose-/Wartungswerkzeuge und den Java-RRD-Export, nicht die Testfälle.
Die Kartierung führt keine dieser Aktionen aus.

Vertiefung: [Werkzeugdokumentation](../docs/tools/readme.md).
