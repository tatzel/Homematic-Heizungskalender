# Codemap: Addon-Lebenszyklus

[Übergeordnete Karte](../codemap.md)

## Verantwortung

[heizkalender](heizkalender) integriert das Addon in die CCU-Zusatzsoftwareanzeige.
Es betreibt keinen eigenen Daemon.

## Aufbau

Ein Shell-`case` unterscheidet leeres Argument beziehungsweise `info`,
`uninstall` und unbekannte Argumente. Es gibt keinen `start`- oder `stop`-Zweig;
unbekannte Argumente enden mit Status 1.

## Daten- und Kontrollfluss

`info` liest die installierte `VERSION` mit Ersatzwert `0.0.0` und gibt
Name, Version, Info-HTML, Konfigurations-URL, Update-URL und die angebotene
Operation `uninstall` aus. Ein eingebettetes Tcl-Skript aktualisiert den
Eintrag `heizkalender` in einer vorhandenen `hm_addons.cfg`.

`uninstall` entfernt die rc.d-Datei, das installierte Addon-Verzeichnis,
den Web-Symlink und den Registrierungseintrag aus `hm_addons.cfg`.
Die beiden bekannten Zweige enden regulär mit Status 0.

## Schnittstellen

Das Installationsskript kopiert diese Quelle nach
`/usr/local/etc/config/rc.d/heizkalender`. Das eingebettete Tcl benötigt `tclsh`.
Registrierung und Deinstallation schreiben auf die CCU und sind keine rein
lesenden Aktionen der Weboberfläche.
