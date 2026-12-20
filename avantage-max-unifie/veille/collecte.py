#!/usr/bin/env python3
"""Veille publique AvantageMax : GitHub README + flux Reddit, sans services payants.

Ce script ajoute automatiquement des *signalements non vérifiés*, jamais des promotions
confirmées. Il n'accède à aucun compte, ne force pas les pages privées et ne contourne
pas les robots.txt. Dépend uniquement de la bibliothèque standard Python.
"""
import argparse
import base64
import csv
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import re
import sys
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from urllib import robotparser
from xml.etree import ElementTree

BASE = Path(__file__).resolve().parents[1]
SOURCES = BASE / "veille" / "sources.json"
DISCOVERIES = BASE / "decouvertes.csv"
CURATED = BASE / "catalogue.csv"
STATUS = BASE / "veille" / "etat.json"
FIELDNAMES = ["Origine", "Nom", "Domaine", "Avantage", "Lien",
              "Eligibilité", "Coût", "Statut"]
UA = "AvantageMaxVeille/1.0 (public student-deals discovery)"
MAX_NEW_PER_RUN = 30
MAX_TOTAL = 600
GITHUB_LINK = re.compile(r"(?<!!)\[([^\]\n]{3,90})\]\((https://[^\s)]+)\)")
SIGNAL = re.compile(r"student|étudiant|etudiant|discount|réduction|reduction|promo|"
                    r"deal|bon.?plan|gratuit|free|offre|education|bourse|"
                    r"scholarship|perks?", re.I)
BLOCKED_HOSTS = {"github.com", "raw.githubusercontent.com", "reddit.com",
                 "www.reddit.com", "youtube.com", "www.youtube.com",
                 "bit.ly", "t.co", "tinyurl.com", "www.myunidays.com",
                 "www.studentbeans.com", "myunidays.com",
                 "studentbeans.com", "discord.gg", "t.me"}
BAD_LABELS = {"website", "here", "link", "visit", "read more", "source",
              "documentation", "official", "apply now", "learn more", "click here"}

def get_url(url, accept, token=None):
    headers = {"User-Agent": UA, "Accept": accept}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = Request(url, headers=headers)
    with urlopen(req, timeout=14) as res:
        return res.read(1_500_000)

def gh_readme(repo):
    # GitHub's public REST API, not a protected webpage or private repository.
    url = "https://api.github.com/repos/" + repo + "/readme"
    blob = get_url(url, "application/vnd.github+json",
                   os.environ.get("GITHUB_TOKEN"))
    doc = json.loads(blob)
    if doc.get("encoding") != "base64":
        raise RuntimeError("README GitHub sans contenu Base64")
    return base64.b64decode(doc["content"]).decode("utf-8", "replace")

def permitted_by_robots(url):
    p = urlsplit(url)
    rp = robotparser.RobotFileParser()
    rp.set_url(p.scheme + "://" + p.netloc + "/robots.txt")
    try:
        # Fail closed when robots.txt is unavailable.
        rp.read()
    except Exception:
        return False
    return rp.can_fetch(UA, url)

def reddit_feed(url):
    if not permitted_by_robots(url):
        raise RuntimeError("Reddit : robots.txt interdit ou indisponible")
    raw = get_url(url, "application/atom+xml,application/xml;q=0.8")
    root = ElementTree.fromstring(raw)
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    posts = []
    for entry in root.findall("atom:entry", ns):
        title = entry.findtext("atom:title", "", ns)
        link = next((el.attrib.get("href") for el in entry.findall("atom:link", ns)
                     if el.attrib.get("href", "").startswith("https://www.reddit.com/")), "")
        if title and link and SIGNAL.search(title):
            posts.append((title, link))
    return posts[:15]

def normalize_url(value):
    try:
        p = urlsplit(value.strip().strip("<>"))
        host = (p.hostname or "").lower()
        if p.scheme != "https" or not host or host in BLOCKED_HOSTS:
            return ""
        if host.endswith(".reddit.com") or host.endswith(".github.com"):
            return ""
        path = re.sub(r"/+", "/", p.path).rstrip("/") or "/"
        # Do not keep tracking/affiliate or query parameters.
        return urlunsplit(("https", host, path, "", ""))
    except ValueError:
        return ""

def normalize_name(value):
    s = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s.casefold()).strip()

def read_rows(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as fp:
        return list(csv.DictReader(fp, delimiter=";"))

def extract_markdown(text, source):
    found = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith(("-", "*", "|", "+")):
            continue
        if not SIGNAL.search(stripped):
            # Curated repo headings could omit "student"; items often have 0€ signs.
            if not any(w in stripped.lower() for w in ("free", "education", "pro", "discount")):
                continue
        for match in GITHUB_LINK.finditer(stripped):
            label = re.sub(r"[*_~]+", "", match.group(1)).strip()
            if label.casefold() in BAD_LABELS or len(label) > 85:
                continue
            url = normalize_url(match.group(2))
            if not url:
                continue
            found.append((label, url))
            break
    return found[:100]

def discover(sources):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    candidates = []
    diagnostics = []
    for source in sources:
        name = source["id"]
        try:
            if source["kind"] == "github_readme":
                offers = extract_markdown(gh_readme(source["repo"]), source)
                for title, url in offers:
                    candidates.append({
                        "Origine": "Veille auto", "Nom": title[:85],
                        "Domaine": "Offres communautaires / GitHub",
                        "Avantage": "Programme cité par une liste communautaire. "
                                    "Avantage et disponibilité à vérifier.",
                        "Lien": url,
                        "Eligibilité": "Signalement : " + name +
                         ". Vérifier l'offre officielle et sa validité en France.",
                        "Coût": "À confirmer",
                        "Statut": "Non vérifié · " + today})
            elif source["kind"] == "reddit_rss":
                for title, url in reddit_feed(source["url"]):
                    if len(title) > 85:
                        title = title[:82] + "..."
                    candidates.append({
                        "Origine": "Veille auto", "Nom": title,
                        "Domaine": "Discussions / Reddit",
                        "Avantage": "Discussion à explorer. Aucune promotion vérifiée.",
                        "Lien": url.split("?")[0],
                        "Eligibilité": "Source : " + name +
                         ". Vérifier toute offre chez le fournisseur officiel.",
                        "Coût": "À confirmer",
                        "Statut": "Non vérifié · " + today})
            diagnostics.append(name + " : OK")
        except (HTTPError, URLError, TimeoutError, ValueError,
                RuntimeError, ElementTree.ParseError, KeyError) as err:
            diagnostics.append(name + " : indisponible (" +
                               str(err)[:110] + ")")
    return candidates, diagnostics

def run(dry_run=False):
    settings = json.loads(SOURCES.read_text(encoding="utf-8"))
    curated = read_rows(CURATED)
    earlier = read_rows(DISCOVERIES)
    candidates, diagnostics = discover(settings["auto_sources"])
    existing_urls = {normalize_url(x.get("Lien", "")) for x in curated + earlier}
    existing_names = {normalize_name(x.get("Nom", "")) for x in curated + earlier}
    new = []
    for x in candidates:
        url = normalize_url(x["Lien"])
        # Reddit discussion URLs are allowed as references, never claims.
        if x["Domaine"] == "Discussions / Reddit":
            url = x["Lien"].rstrip("/")
        key_name = normalize_name(x["Nom"])
        if not url or key_name in existing_names or url in existing_urls:
            continue
        if len(earlier) + len(new) >= MAX_TOTAL or len(new) >= MAX_NEW_PER_RUN:
            break
        new.append(x)
        existing_urls.add(url)
        existing_names.add(key_name)
    for line in diagnostics:
        print(line)
    print("Candidats reçus :", len(candidates),
          "nouveaux :", len(new), "historique :", len(earlier))
    if dry_run:
        return 0
    if new:
        DISCOVERIES.parent.mkdir(parents=True, exist_ok=True)
        with DISCOVERIES.open("w", encoding="utf-8", newline="") as fp:
            w = csv.DictWriter(fp, fieldnames=FIELDNAMES, delimiter=";",
                               quoting=csv.QUOTE_MINIMAL)
            w.writeheader()
            w.writerows(earlier + new)
        print("Ajoutés dans", DISCOVERIES)
    status = {
        "last_checked": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "run_status": "Terminé ; les sources inaccessibles sont ignorées",
        "new_items": len(new),
        "total_discoveries": len(earlier) + len(new),
        "source_results": diagnostics,
    }
    STATUS.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    return 0

def self_test():
    assert normalize_url("https://example.com/education/?utm_source=a#x") == "https://example.com/education"
    assert normalize_url("http://example.com/") == ""
    assert normalize_url("https://github.com/x/y") == ""
    text = "- [Mon Service Student](https://service.example/education/) 100% free\n"
    assert extract_markdown(text, {}) == [("Mon Service Student", "https://service.example/education")]
    print("Tests unitaires : OK")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        sys.exit(0)
    sys.exit(run(dry_run=args.dry_run))
