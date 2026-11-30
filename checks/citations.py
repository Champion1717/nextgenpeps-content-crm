"""Resolve every PMID in a content file against PubMed before the build.

A deliverable whose selling point is verified facts cannot ship a citation
nobody fetched. Fabricated references are the characteristic failure of any
model writing scientific copy, so this runs on every pull request.
"""
import json, re, sys, time, urllib.parse, urllib.request

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
UA = {"User-Agent": "nextgenpeps-content-crm/1.0 (+admin@nextgenpeps.com)"}


def fetch(pmids, retries=3):
    if not pmids:
        return {}
    q = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(pmids), "retmode": "json"})
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(f"{EUTILS}?{q}", headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode()).get("result", {})
        except Exception as e:          # noqa: BLE001 - network flake, retry
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise SystemExit(f"could not reach PubMed after {retries} tries: {last}")


def verify(pmids):
    result, report = fetch(pmids), []
    for p in pmids:
        rec = result.get(p)
        if not rec or rec.get("error"):
            report.append({"pmid": p, "status": "NOT FOUND"})
            continue
        report.append({
            "pmid": p, "status": "verified",
            "title": rec.get("title", "").rstrip("."),
            "journal": rec.get("source", ""),
            "year": (rec.get("pubdate", "") or "").split(" ")[0],
        })
    return report


def pmids_in(text):
    found = re.findall(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)", text)
    found += re.findall(r"\bPMID:?\s*(\d{4,9})\b", text)
    seen, out = set(), []
    for p in found:
        if p not in seen:
            seen.add(p); out.append(p)
    return out


if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf-8").read()
    pm = pmids_in(src)
    print(f"{len(pm)} PMIDs found in {sys.argv[1]}")
    rep = verify(pm)
    bad = [r for r in rep if r["status"] != "verified"]
    for r in rep:
        if r["status"] == "verified":
            print(f"  [ok]   {r['pmid']}  {r['journal']} {r['year']}  {r['title'][:72]}")
        else:
            print(f"  [FAIL] {r['pmid']}  NOT FOUND IN PUBMED")
    json.dump(rep, open("/tmp/citation_report.json", "w"), indent=1)
    print(f"\n{len(rep)-len(bad)}/{len(rep)} verified")
    sys.exit(1 if bad else 0)
