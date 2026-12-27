#!/usr/bin/env python3
"""Read-only Git metadata verification and offline, allowlisted Mythos staging.

Never downloads media or reads historic SQL/guestbook data. No deployment.
"""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from html import escape
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "DEPENDENCIES.json"
PAGES = {
    "anthropic-mythos.html",
    "recurring-anthropic-mythos.html",
    "import-your-data.html",
    "mythos.html",
}
PUBLIC_LINKS = {
    "https://djjessejay.ch/",
    "https://djjessejay.ch/BDSN/booking.html",
    "https://djjessejay.ch/BDSN/music.html",
    "https://soundcloud.com/jessejay",
    "https://soundcloud.com/jessejay/sets/djjessejay",
}
REPLACEMENTS = {
    "contact.php": "https://djjessejay.ch/BDSN/booking.html",
    "music.php": "https://djjessejay.ch/BDSN/music.html",
}


def require(ok, text):
    if not ok:
        raise ValueError(text)


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], timeout=30
    )


def metadata(repo, commit, path):
    require(re.fullmatch(r"[a-f0-9]{40}", commit), "Invalid commit")
    line = git(repo, "ls-tree", "-l", commit, "--", path).decode().strip()
    fields, actual = line.split("\t", 1)
    mode, objtype, blob, size = fields.split()
    require(actual == path and mode == "100644" and objtype == "blob",
            f"Not an ordinary tracked file: {path}")
    return blob, int(size)


def verify(repo, commit, path, blob, size):
    require(metadata(repo, commit, path) == (blob, size),
            f"Blob or size mismatch: {path}")


class StaticAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        require(tag not in {"script", "iframe", "form", "object", "embed",
                            "link", "base", "audio", "video"},
                f"Prohibited tag: {tag}")
        for key, value in attrs:
            require(not key.lower().startswith("on"), "Event handler")
            require(key not in {"src", "srcset", "action", "srcdoc"},
                    f"External execution/resource: {key}")
            if key == "http-equiv":
                raise ValueError("HTTP-equiv meta")
            if key == "href":
                self.links.append(value)
            if key == "id":
                self.ids.add(value)

    handle_startendtag = handle_starttag


def audit(text):
    require(not re.search(r"\burl\s*\(|@import\b", text, re.I),
            "CSS resource loading")
    parser = StaticAudit()
    parser.feed(text)
    for link in parser.links:
        if link and link.startswith("#"):
            require(link[1:] in parser.ids, f"Missing fragment: {link}")
        else:
            require(link in PUBLIC_LINKS | PAGES | {"home.html", "index.html"},
                    f"Unapproved link: {link}")


def stage_page(raw, name):
    require(name in PAGES, "Unknown page")
    text = raw.decode("utf-8", errors="strict")
    for old, new in REPLACEMENTS.items():
        # Rewrite only the two known legacy dead navigation links.
        if name == "mythos.html":
            require(text.count(f'href="{old}"') == 1,
                    f"Expected navigation link missing: {old}")
            text = text.replace(f'href="{old}"', f'href="{new}"')
        else:
            require(f'href="{old}"' not in text, "Unexpected legacy link")
    audit(text)
    return text.encode("utf-8")


def navigation():
    links = "".join(
        f'<li><a href="{escape(name)}">{escape(name.removesuffix(".html"))}'
        "</a></li>" for name in sorted(PAGES)
    )
    text = (
        '<!doctype html><html lang="de"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>Mythos · Legacy-Migrationskandidat</title>"
        "<style>body{max-width:720px;margin:2rem auto;padding:1rem;"
        "background:#091426;color:#eaf6ff;font:1rem system-ui}"
        "a{color:#5de4ff}li{margin:1rem 0}</style>"
        "<h1>Mythos · Legacy-Migrationskandidat</h1>"
        "<p>Offline vorbereitete Navigation; keine produktive Freigabe.</p>"
        f"<ul>{links}</ul><p><a href=\"https://djjessejay.ch/\">"
        "DJ Jesse Jay</a></p></html>"
    )
    audit(text)
    return text.encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(source, archive, out):
    m = json.loads(MANIFEST.read_text())
    require(m["schema"] == "djjj.legacy-migration/1", "Unknown manifest")
    require(m["linkReplacements"] == REPLACEMENTS, "Changed replacements")
    sref = m["repositories"]["mythos"]["commit"]
    aref = m["repositories"]["archive"]["commit"]
    require({row["path"] for row in m["mythosPages"]} == PAGES
            and len(m["mythosPages"]) == len(PAGES), "Page allowlist mismatch")

    # Git tree checks only, including the SQL dump. No git show/cat-file
    # for any original database, guestbook or media object.
    for row in m["adopted"]:
        verify(archive, aref, row["path"], row["gitBlob"], row["bytes"])
        if row["sourceRepository"] == m["repositories"]["mythos"]["name"]:
            verify(source, row["sourceCommit"], row["sourcePath"],
                   row["gitBlob"], row["bytes"])
    for row in m["workerReferences"]:
        verify(source, sref, row["path"], row["gitBlob"], row["bytes"])

    out = out.resolve()
    require(not out.exists(), "Output exists; will not overwrite")
    require(out.parent.is_dir(), "Output parent must exist")
    require(not out.is_relative_to(source.resolve())
            and not out.is_relative_to(archive.resolve()),
            "Output must be outside source and archive repository")
    results = []
    # Temp directory next to destination permits atomic publication of the
    # local candidate only. Never stage a partial result.
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp) / "site"
        work.mkdir()
        for row in m["mythosPages"]:
            name = row["path"]
            verify(source, sref, name, row["gitBlob"], row["bytes"])
            raw = git(source, "show", f"{sref}:{name}")
            require(len(raw) == row["bytes"], f"Size mismatch: {name}")
            rendered = stage_page(raw, name)
            (work / name).write_bytes(rendered)
            results.append({"path": name, "sourceBlob": row["gitBlob"],
                            "sourceSha256": digest(raw),
                            "stagedSha256": digest(rendered),
                            "bytes": len(rendered)})
        for name in ("index.html", "home.html"):
            raw = navigation()
            (work / name).write_bytes(raw)
            results.append({"path": name, "sourceBlob": None,
                            "stagedSha256": digest(raw), "bytes": len(raw)})
        require({p.name for p in work.iterdir()} == PAGES |
                {"index.html", "home.html"}, "Unexpected output")
        require(not out.exists(), "Output appeared during stage")
        work.rename(out)
    return {"status": "PASS_LOCAL_ONLY", "sourceCommit": sref,
            "archiveCommit": aref, "verifiedAdopted": len(m["adopted"]),
            "sourceWorkersExcluded": len(m["workerReferences"]),
            "publicDeploymentVerified": False, "files": results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    print(json.dumps(build(args.source, args.archive, args.out), indent=2))


if __name__ == "__main__":
    main()
