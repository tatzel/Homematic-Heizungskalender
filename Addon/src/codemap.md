# Codemap: Addon-Paketquellen

[Übergeordnete Karte](../codemap.md)

## Verantwortung

Dieses Verzeichnis liefert die Paketversion, das Installationsskript,
die Webanwendung und den CCU-Lebenszykluseintrag.

## Aufbau

| Einstieg | Aufgabe |
| --- | --- |
| [VERSION](VERSION) | Eigenständige Addon-Version |
| [update_script](update_script) | Shellinstallation mit Fehlerpfad `fail` |
| [heizkalender/codemap.md](heizkalender/codemap.md) | Webanwendung |
| [rc.d/codemap.md](rc.d/codemap.md) | Registrierung und Deinstallation |

## Daten- und Kontrollfluss

`update_script` prüft die Einhängung von `/usr/local`, bereitet Zielverzeichnisse
vor und ersetzt `/usr/local/addons/heizkalender/www` vollständig.
Es kopiert `VERSION` und das rc.d-Skript, setzt dessen Ausführungsrechte
und richtet den Web-Symlink unter
`/usr/local/etc/config/addons/www/heizkalender` auf das installierte `www` ein.
Abschließend werden Linktyp, Linkziel und `sync` geprüft.

`fail` protokolliert erkannte Operationsfehler und beendet mit Status 1.
Es gibt keinen Rollback; ein Kopierfehler nach Entfernen alter Webdateien
erfordert manuelle Reparatur. Erfolgreiche Installation endet mit Status 0.

## Schnittstellen

Das Skript erwartet die entpackten Paketquellen im Arbeitsverzeichnis.
Es verwendet CCU-Dateisystempfade, Shellwerkzeuge und `logger`.
Die Metadatenregistrierung liegt im rc.d-Skript, nicht in der Webanwendung.
