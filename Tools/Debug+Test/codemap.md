# Codemap: Diagnose und gezielte Wartung

[Übergeordnete Karte](../codemap.md)

## Verantwortung

Trotz des Verzeichnisnamens enthält dieser Bereich neben Tests auch eigenständige
Diagnose-, Sicherungs- und Wartungswerkzeuge. Nur diese Werkzeuge und der
RRD-Export werden kartiert. `Test-*`, `Tool-Test*` und
`Sammlung-Hilfs-Skripte.hsc` bleiben außerhalb des Umfangs.

## Aufbau und Einstiegspunkte

| Quelle | Aufgabe und Wirkung |
| --- | --- |
| [Tool-Diagnose Raumzuordnung ChurchTools.hsc](Tool-Diagnose%20Raumzuordnung%20ChurchTools.hsc) | Liest Ressourcen-/Raumlisten, zeigt Positionszuordnung und Existenz der Raumvariablen |
| [Tool-Diagnose Geraetereferenzen.hsc](Tool-Diagnose%20Geraetereferenzen.hsc) | Liest Raumkonfiguration, prüft Existenz referenzierter Sensoren und Schaltaktoren |
| [Tool-Raumvariablen als Tabelle.hsc](Tool-Raumvariablen%20als%20Tabelle.hsc) | Gibt die Felder vorhandener Raumvariablen als Markdown-Tabelle aus |
| [Tool-Log des Heizkalenders ausgeben.hsc](Tool-Log%20des%20Heizkalenders%20ausgeben.hsc) | Sucht in ausgewählten jüngsten Logdateien und begrenzt die Ausgabe |
| [Tool-Log der Heizkurvenkontrolle ausgeben.hsc](Tool-Log%20der%20Heizkurvenkontrolle%20ausgeben.hsc) | Filtert Heizkurvenereignisse aus Logdateien |
| [Tool-CloudMatic Diagramm-Dump.hsc](Tool-CloudMatic%20Diagramm-Dump.hsc) | Liest Diagramm-Systemvariablen und gibt serialisierte Konfiguration/Werte aus |
| [Tool-CloudMatic Diagramm-Load.hsc](Tool-CloudMatic%20Diagramm-Load.hsc) | Legt aus eingebetteten Daten fehlende Variablen an und schreibt Werte |
| [Tool-Heizgruppen eTRV Modus setzen.hsc](Tool-Heizgruppen%20eTRV%20Modus%20setzen.hsc) | Prüft Einzelthermostate und schreibt `CONTROL_MODE` gemäß `automode` |
| [Tool-HMIPServer Neustart.hsc](Tool-HMIPServer%20Neustart.hsc) | Startet `/etc/init.d/S62HMServer` neu und legt/beschreibt `HMIP-Log` |
| [Tool-Alle Systemvariablen löschen.hsc](Tool-Alle%20Systemvariablen%20l%C3%B6schen.hsc) | Durch `quit` gesperrtes Löschwerkzeug für präfixbezogene Systemvariablen |
| [Tool-Alle Systemvariablen und Programme löschen.hsc](Tool-Alle%20Systemvariablen%20und%20Programme%20l%C3%B6schen.hsc) | Durch `quit` gesperrtes Löschwerkzeug für präfixbezogene Variablen und Programme |
| [DumpRRD.java](DumpRRD.java) | Öffnet RRD-Datei lesend und exportiert XML in den angegebenen Zielpfad |

## Daten- und Kontrollfluss

Diagnosewerkzeuge zerlegen Listen und Raumwerte, prüfen ReGa-Objekte und
geben Ergebnisse mit `WriteLine` aus. Existenzprüfungen sind keine Prüfung
der tatsächlichen Gerätausführung. Die Logwerkzeuge verwenden Shellbefehle
wie `grep`, `sort` und `tail`; ihre Quellen sind im Code auf
`/media/usb1/HK-*.log` eingestellt und müssen zum jeweiligen Datenträger passen.

CloudMatic-Dump erzeugt Daten für die manuelle Übernahme in den Load-Code.
Load schreibt Systemvariablen. Löschwerkzeuge und Serverneustart sind
gesonderte destruktive beziehungsweise betriebswirksame Aktionen.

## Schnittstellen

ReGa-Werkzeuge benötigen die passende CCU-Objektstruktur und skriptspezifische
Präfixe, Listen und Pfade. `DumpRRD.java` benötigt Java und RRD4J;
Argument 1 ist die RRD-Eingabe, Argument 2 die XML-Ausgabe.
Es exportiert Messdaten, ohne die ReGa-Steuerung aufzurufen.

Vertiefung: [Diagnosewerkzeugdokumentation](../../docs/tools/debug-test.md).
Es wurden keine Werkzeuge ausgeführt oder Gerätewerte geändert.
