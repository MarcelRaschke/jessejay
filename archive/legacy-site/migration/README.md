# Legacy-Konsolidierung – statischer Mythos-Migrationskandidat

Stand 2026-12-27. Diese Ergänzung zu ../MANIFEST.json verschiebt oder löscht keine Originale.
`DEPENDENCIES.json` bindet den historischen Datensatz an konkrete Git-Commits, Blob-IDs
und Dateigrößen. Alle drei bereits übernommenen Originale sind als identische Git-Blobs
nachgewiesen; die SQL- und Medieninhalte werden dabei nicht geöffnet.

Nachtrag 2026-12-31: `db/djjessejay.sql` ist auf `main` durch `db/auftrittsarchiv-2000-2015.sql` ersetzt.
`DEPENDENCIES.json` beschreibt weiterhin den gepinnten Stand vom 27.12. und bleibt deshalb unverändert.

## Repo-Rollen

- `jessejay`: Historisches Archiv, keine GitHub Pages. Hier bleibt der Originalbestand.
- `jessejay.org`: abweichende historische Kopie; keine GitHub Pages, aber CNAME und
  externe Abhängigkeiten sind vor einer Archivierung getrennt zu prüfen. Kein Löschen.
- `djjessejay-`: aktive GitHub-Pages-Seiten. Vier Mythos-Seiten sind öffentlich
  erreichbar (HTTP 200). Bestehende Workflows veröffentlichen den Repo-Inhalt; ein
  neuer Release sollte nur ein explizit erlaubtes statisches Artefakt verwenden.
  Worker-Quellen bleiben getrennt vom statischen Kandidaten.

## Lokaler, reproduzierbarer Migrationskandidat

Die vier HTML-Quellen werden vom gepinnten Commit im Legacy-Repository ausgelesen.
Drei werden byteidentisch übernommen. `mythos.html` erhält ausschließlich zwei
explizite Link-Korrekturen zur aktuellen Booking- und Musikseite. `index.html`
und `home.html` sind eine neue neutrale Navigation. Der Staging-Ordner enthält
genau sechs HTML-Dateien, keine Skripte, keine Rohdaten, keine historischen
Datenbank-/Medienartefakte, keine Worker, keine Repo-Metadaten.

```sh
python archive/legacy-site/migration/verify_and_stage.py \
  --source /path/to/djjessejay- \
  --archive /path/to/jessejay \
  --out /path/to/new-empty-parent/mythos-candidate
```

Der Zielordner darf noch nicht existieren und muss außerhalb beider Repositorys
liegen. Die gespeicherten Commits müssen lokal verfügbar sein. Der Builder
prüft Git-Blobs, Dateigrößen und eine explizite Link-/Ressourcen-Allowlist; bei
einem neuen Script, Remote-Asset, Pfad oder abweichenden Blob bricht er ab.

Tests: `cd archive/legacy-site/migration && python -m unittest -v`.
Der tatsächliche Build vom 27.12. und seine SHA-256-Dateihashes sind in
`STAGE-REPORT.json` dokumentiert. Sechs lokale HTTP-Byteprüfungen erfolgreich;
vier bewusst ausgeschlossene Ressourcenklassen liefern lokal 404. Ein bereits
vorhandenes Ziel wird nicht überschrieben.

## Go/No-Go vor einer Umstellung

1. Menschlicher Review der vier Seiten, Linkziele, Rechte und des Staging-Artefakts.
2. Alle aktiven Pages-/Worker-Verbindungen und Domainzuordnungen auf der
   autorisierten Infrastruktur prüfen. Worker-Quellen nicht versehentlich mit ausliefern.
3. Ziel und Rückrollweg separat freigeben; zunächst isoliertes Staging, keine
   Änderung an produktiven DNS-, Access-, Worker- oder Branch-Default-Regeln.
4. Nach autorisierter Auslieferung die vier alten öffentlichen URL-Pfade,
   Ziel-Hashes und Links erneut prüfen. Vor einer Archivierungsentscheidung muss
   jede tatsächliche Abhängigkeit migriert oder bewusst erhalten worden sein.
5. GitHub-Archivierung ist eine eigene, menschlich freizugebende Entscheidung.
   Sie ist keine Bereinigung von bereits veröffentlichten historischen Daten.

**Status:** lokaler Kandidat und Metadatenprüfung bestanden; kein Deployment,
keine Archivierung, keine Veröffentlichung des Kandidaten. Originale bleiben
an ihrem Ort. Rollback für die reine Dokumentations-/Builder-Änderung: PR-Revert.
