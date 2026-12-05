# Gemeinsam genutzte Schaltaktoren

Vom Projektstamm ausführen:

```sh
python3 Tests/Skript3-Gemeinsame-Aktoren/test_gemeinsame_aktoren.py
python3 Tests/Skript3-Schalterfolg/test_schalterfolg.py
```

Die Tests übersetzen die produktive Vorbereitung sowie Normal-, Nacht- und
Auffangblöcke mit einer lokal erweiterten Variante des vorhandenen HSC-Mocks.
Die vorbereitete Raum-Aktoren-Liste ist lokal; zusätzliche Systemvariablen sind
nicht nötig.
Sie prüfen beide Terminreihenfolgen, das letzte Terminende, kanalweise
Ausschaltung, echte Kanal-IDs für Aliase und getrennte Gerätekanäle,
HS-Sensorausschluss, leere Aktorfelder, Zeitgrenzen, ungültige Intervalle,
Dauerzustände, live geänderte Raumzustände und unverändertes H/V-Verhalten.
Fehlende Aktoren und Datenpunkte verhindern keine anderen Einzelbefehle.
Ein fester Quellblock-Prüfwert schützt die unveränderten Sonderbefehle,
ohne eine lokale Sicherungsdatei vorauszusetzen.

Zeitbedarf stammt aus der Schaltliste, nicht allein aus Status 1. Nur aktive
normale Intervalle über 300 Sekunden schützen. Das entspricht dem bestehenden
EIN-Block und dessen Auffangprüfung: Ein bereits eingeschalteter, nachträglich
auf höchstens 300 Sekunden verkürzter Termin wird nicht länger in der
EIN-Bedarfsliste geführt und durch die Auffangprüfung beendet. Ein eigener
Test belegt dieses Verhalten auch für Status 1.

Fremde Raumzustände werden beim Ausschalten live gelesen. Dauer-Ein schützt,
Dauer-Aus ohne gültige HK4-Anforderung schützt nicht. Die eigene endende Phase schützt nicht durch das
bestehende AUS-Toleranzfenster vor sich selbst. Nur fremd benötigte Kanäle
bleiben an, der auslaufende Raum wird unabhängig davon Aus.

Eine normale fremde Phase schützt nur bis einschließlich 160 Sekunden vor
ihrem Ende. Sobald ihr eigenes vorgezogenes AUS-Fenster geöffnet ist,
zählt sie nicht mehr als schützender Bedarf. So können sich gleichzeitig
oder kurz nacheinander endende Räume nicht gegenseitig auf Aus setzen,
ohne den gemeinsamen Kanal auszuschalten. Ein weiterer später endender
Termin desselben Raums schützt weiterhin. Mehrlauf-Tests prüfen beide
Reihenfolgen und den Folgelauf außerhalb der AUS-Fenster, einschließlich
des tatsächlichen Relaiszustands. Neu startende Räume mit Status 0 schützen
weiterhin unabhängig von der Eintragsreihenfolge.

Vor jedem einzelnen AUS wird nach einem anderen benötigenden Raum mit derselben
Kanal-ID gesucht. Der Raumstatus wird dabei live gelesen. Es gibt keinen
Raumstatus-Snapshot, keine zusätzliche Einrichtung und keine neue Konfiguration.

## Upstream-Aufbereitung und private Aktorsteuerung

Grundlage ist die vollständige Skript-3-Fassung aus `7ac8248`, dem letzten
Upstream-Stand vor der Dateilöschung. Die Aufbereitung von `RaumAktorenListe`
und die drei Schaltpfade bleiben erhalten. Nur der private Schutz gemeinsam
genutzter Aktoren wird ergänzt; eine zusätzliche Arbeitsliste mit Zeitflags
oder gespeicherten Kanal-IDs wird nicht eingeführt.

Die eigenen Aktoren werden einmal je konfiguriertem Raum aufbereitet und in
Normal-, Nacht- und Auffangpfad wiederverwendet. Die normale Verarbeitung folgt
der Upstream-Raumauswahl und verarbeitet die Schaltliste in Original-Reihenfolge.
Nacht und Auffang durchlaufen die vorbereiteten konfigurierten Räume.

Die private Schutzprüfung liest vor jedem AUS die aktuellen fremden Raumwerte
und vergleicht die Kanalobjekt-IDs. Sie berücksichtigt konfigurierte Räume mit
Dauer-Ein sowie die Heizphasen aus der Schaltliste, auch für fremde Räume ohne
aktuelle Zuordnung. Die eigene vorbereitete Aktorliste hat den Stand vom
Laufbeginn; fremde Aktorzuordnung und fremder Status werden live geprüft.

Zusätzlich wird die optionale HK4-Liste mit dem echten Leseblock und der
produktiven Validierung anhand der vorbereiteten Raum-Aktoren-Liste geprüft.
Ein gültiger fremder HS-Frostbedarf schützt in allen drei AUS-Pfaden auch bei
Status 0 oder 2 ohne Kalenderintervall, bevor der Frostloop den Status verändert.
Ungültige oder nicht konfigurierte Anforderungen schützen nicht. Eigene andere
Kanäle und der eigene Raumstatus bleiben unabhängig; Aliasnamen werden weiterhin
über Kanal-IDs verglichen. Die Tests prüfen auch das Entfernen des letzten Bedarfs.

Dies sind lokale Quellblock-Mocks, keine ReGa-Syntaxprüfung, Funkbestätigung
oder CCU-Laufzeittests. Sie ersetzen keinen kontrollierten Anlagenversuch.
