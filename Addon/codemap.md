# Codemap: Addon

[Gesamtkarte](../codemap.md) | [Paketquellen](src/codemap.md)

## Verantwortung

Dieses Verzeichnis enthält den Paketbau und die Quellen der lesenden
Heizkalender-Weboberfläche. Die Addon-Shellinstallation gehört dazu, der
Windows-Installer nicht.

## Aufbau

- [build.sh](build.sh) ist der lokale Einstieg für den Paketbau.
- [src/codemap.md](src/codemap.md) beschreibt Version, Installation und Paketinhalt.
- `build/` enthält erzeugte Archive und temporäre Paketkopien, keine Kernquellen.

## Daten- und Kontrollfluss

`build.sh` liest `src/VERSION`, kopiert `VERSION`, `update_script`,
`heizkalender/www` und `rc.d` in ein temporäres Staging-Verzeichnis und setzt
dort Ausführungsrechte. Ein sortiertes SHA-256-Manifest und die Paketkopien
werden als `build/heizkalender-addon-<Version>.tar.gz` archiviert.
Die Quellen selbst werden dabei nicht umgeschrieben.

Der Paketbauer übernimmt die ausgewählten Verzeichnisse ohne macOS-Metadaten
und ohne `codemap.md`. Die Codemaps bleiben Entwicklungsdokumentation und
erscheinen weder im Archiv noch im Prüfsummenmanifest.

## Schnittstellen

Der Bau benötigt Shell, `tar`, `find`, `sort` und `sha256sum` oder `shasum`.
Die Installation auf der CCU erfolgt durch `src/update_script` und ist nicht
Teil eines lokalen Paketbaus. Die Addon-Version steht ausschließlich in
`src/VERSION`, unabhängig von Datumsständen der ReGa-Skripte.

Vertiefung: [Addon-Entwicklerdokumentation](../docs/addon/entwickler.md).
