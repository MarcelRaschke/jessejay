# Legacy-Bestand (jessejay / jessejay.org / djjessejay-)

Dieser Ordner führt zusammen, was von der Legacy-Website den Umzug verdient. Grundlage ist die Inventur
in [jessejay#31](https://github.com/MarcelRaschke/jessejay/issues/31) vom 2026-12-25: `git ls-files` plus
SHA-256 je Datei über alle drei Klone, ergänzt um `file`-Typ und Byte-Größe. Maschinenlesbar steht alles in
[`MANIFEST.json`](MANIFEST.json).

## Ergebnis in einem Satz

Keine der drei Kopien ist ein vertrauenswürdiger Bestand: bei 25 von 61 gemeinsamen Dateien weicht der
Inhalt ab, in `jessejay.org` sind 31 Dateien von Archiv- und SWF-Größen überschrieben, in `djjessejay-`
sind Dateien auf 0 bzw. 6 Byte abgeschnitten. Übernommen wird deshalb nur, was nachweislich einmalig und
lesbar ist.

## Übernommen

| Pfad | Herkunft | Größe | Rolle |
| --- | --- | --- | --- |
| `db/auftrittsarchiv-2000-2015.sql` | `djjessejay-`: `auftrittsarchiv-2000-2015.sql` | 251 924 B | Datenbank-Dump mit vollständigem Dateiende; `guestbook` ohne Datensätze, Newsletter-Adresse geleert. Ersetzt `db/djjessejay.sql` |
| `snapshots/homepage-djjessejay-variant.html` | `djjessejay-`: `home.html` | 18 258 B | eigenständige de-CH-Startseite, keine Dublette (Wort-Jaccard 0.07 gegen beide modernen Startseiten) |
| `snapshots/homepage-variant-2000s.html` | `jessejay`: `jessejay.css` (umbenannt) | 2 940 B | HTML-Startseite, die unter einem CSS-Dateinamen lag; Quelle selbst beschädigt (`<meta favico`), unverändert übernommen |

`jessejay.css` im Wurzelverzeichnis gibt es deshalb nicht mehr. Sie war **kein** Stylesheet, sondern diese
HTML-Seite, und keine Seite des Repos referenzierte sie — die Seiten binden `_css/jessejay.css` ein
(3 Treffer in `missingplugins_*.html`, `contact.php`).

### Dump importieren

Der Dump liegt byte-identisch zur Quelle hier. Nach `LOCK TABLES guestbook` fehlt ein `UNLOCK TABLES`, deshalb
bricht ein direkter Import mit Fehler 1100 ab. So läuft er durch (getestet mit MariaDB, 8 Tabellen, 1371 Events):

```sh
sed '/^LOCK TABLES `guestbook` WRITE;$/a UNLOCK TABLES;' db/auftrittsarchiv-2000-2015.sql | mariadb ZIELDATENBANK
```

## Bleibt an seinem Ort (nicht dupliziert)

Diese Dateien liegen bereits intakt im Repo; das Manifest führt sie mit Prüfsumme auf, statt sie ein
zweites Mal abzulegen: `_css/jessejay.css` (echtes Stylesheet, 1 532 B), `_js/scripts.js` (866 B),
`news.sql`, `imageTable.sql`, `links.sql`, `soundTable.sql`, `biography.xml`, `home.htm`, `home.html` sowie
die Mediendateien `DJPult.gif`, `JesseJayBanner.mov`, `RadioStudio.mov`.

`michi.swf` liegt ebenfalls hier, ist aber kein Flash, sondern ein HTML-Dokument unter falschem Dateinamen, und
zwar in allen Versionen der drei Repos. Das Original fehlt.

`jessejay` ist damit der Ort der Original-Substanz: es ist das einzige der drei Repos mit echtem
Stylesheet, echtem JavaScript, einer unverfälschten `home.html` (HTML 4.01, CRLF) und den Medien.

## Bewusst nicht übernommen

- **`jessejay.org`** — dort sind 31 Dateien auf die Wayback- bzw. SWF-Größe gebracht
  (`home.html`, `gbook.htm`, `links.php`, `music.php`, `news.php`, `contact.php`, `events.php`,
  `gallery.php` …). Unter den Dateinamen liegt nicht mehr der ursprüngliche Inhalt. Einzige Ausnahmen ohne
  Archivwert: `README.md` und `CNAME` (zeigt auf `jessejay.ch`, obwohl Pages dort nicht aktiv ist — toter
  Rest, keine Domain-Bindung).
- **`djjessejay-`: abgeschnittene Dateien** — `contact.php` und `news.php` sind 0 Byte, `events.php`,
  `gallery.php` und `gbook01.htm` enthalten 6 Byte `@codex`. Das ist ein abgebrochener Schreibvorgang,
  kein Inhalt.
- **`djjessejay-`: Fremdinhalt** — `anthropic-mythos.html`, `mythos.html`,
  `recurring-anthropic-mythos.html`, `workers/anthropic-mythos-assistant.js`,
  `scripts/smoke_m10_*.py` sowie `.vs/`-Artefakte eines anderen Themas gehören nicht zum Legacy-Bestand.
- **`gbook*.htm`** — in allen drei Repos Wayback-Machine-Snapshots (`<title>Wayback Machine</title>`,
  141 517 B), keine Quelle. Sie bleiben vorerst an ihrem Ort; als Evidenz gehören sie verlinkt, nicht
  eingelagert.

- **`guestbook.sql`** — enthielt personenbezogene Daten Dritter (revDSG), in allen drei Repos aus `main` entfernt
  und bewusst nicht archiviert.
- **`evenTable.xml`** — Teilexport mit 25 Events, die alle auch in `db/auftrittsarchiv-2000-2015.sql` stehen.

## Was das für die drei Repos bedeutet

1. `jessejay` bleibt — hier liegt die Original-Substanz und ab jetzt auch der gerettete Datenbankstand.
2. `jessejay.org` kann ohne Inhaltsverlust archiviert werden.
3. `djjessejay-` erst archivieren, nachdem die Datenbank hier angekommen ist (erledigt) und die
   Fremdinhalte anderswo gesichert sind.

Die Archivierung eines Repos ist eine Einstellung auf GitHub und wird dort ausgeführt, nicht aus diesem
Repository heraus.
