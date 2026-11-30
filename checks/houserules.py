import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "build"))
import render

LABS = ["bioviridian","biovirdians","bioregen","janoshik","colmaric","analytica"]
GLP_BANNED = [r"\bsemaglutide\b", r"\btirzepatide\b", r"\bretatrutide\b",
              r"\bozempic\b", r"\bwegovy\b", r"\bmounjaro\b", r"\bzepbound\b"]
# "human" is legitimate inside the compound name only
COMPOUND_OK = re.compile(r"human chorionic gonadotropin", re.I)
HUMAN_FRAME = [r"\bpatients?\b", r"\bthe body\b", r"\byour body\b", r"\bin humans\b",
               r"\bhuman subjects?\b", r"\bpeople who\b", r"\bdosage for\b",
               r"\bclinical trials?\b", r"\bplacebo\b", r"\bhunger\b", r"\bappetite\b",
               r"\bbody weight\b", r"\bweight loss\b", r"\bthe diet\b", r"\bcalorie cuts?\b",
               r"\bside effects?\b", r"\bsymptoms?\b"]
# Route words alone are legitimate in pharmacokinetic specs ("subcutaneous in research models").
# Only flag when paired with instruction or quantity context.
DOSING = [r"\b(?:inject|administer|dose|dosing)\b[^.]{0,40}\b\d+\s*(?:mg|mcg|iu|ml|units?)\b",
          r"\b\d+\s*(?:mg|mcg|iu|ml|units?)\b[^.]{0,40}\b(?:inject|administer|per dose|daily|twice)\b",
          r"\bhow much to (?:take|inject|use)\b", r"\bper kg of body\b", r"\byour dose\b",
          r"\bdosing (?:protocol|schedule|guide)\b", r"\brecommended dose\b",
          r"\b(?:inject|administer) (?:it|this|the)\b"]
SHIPPING_BAD = [r"\bsame[- ]day\b", r"\bships? today\b", r"\bovernight\b"]
VENDOR_FAIL = [r"\bcompetitors?\b", r"\bother (?:vendors|suppliers|sellers|stores)\b",
               r"\bthese suppliers\b", r"\bvendors? (?:supply|provide)\b"]
VENDOR_WARN = [r"\bsuppliers?\b", r"\bvendors?\b", r"\bsupplier website\b"]

def strip_tags(s): return re.sub(r"<[^>]+>", "", s)

def text_of(b):
    t = b.get("type")
    if t in ("p",) or re.fullmatch(r"h[1-4]", t or ""): return b.get("text","")
    if t in ("ul","ol"): return " ".join(b.get("items",[]))
    if t == "table":
        return " ".join(b.get("headers",[])) + " " + " ".join(c for r in b.get("rows",[]) for c in r)
    return ""

def lint(blocks):
    findings = []
    seen = {}
    def add(sev, rule, i, snippet, term=None):
        key = (rule, i)
        if key in seen:
            if term and term not in seen[key]: seen[key].append(term)
            return
        seen[key] = [term] if term else []
        findings.append([sev, rule, i, snippet.strip()[:120], seen[key]])

    full = []
    for i, b in enumerate(blocks):
        raw = text_of(b)
        plain = strip_tags(raw)
        full.append(plain)
        if "—" in raw or "–" in raw:
            add("FAIL","em-or-en-dash",i,raw)
        for lab in LABS:
            if re.search(r"\b"+lab+r"\b", plain, re.I):
                add("FAIL","names-a-lab",i,plain)
        for pat in GLP_BANNED:
            if re.search(pat, plain, re.I): add("FAIL","glp-not-code-name",i,plain)
        for pat in DOSING:
            if re.search(pat, plain, re.I): add("FAIL","dosing-guidance",i,plain)
        for pat in SHIPPING_BAD:
            if re.search(pat, plain, re.I): add("FAIL","shipping-claim",i,plain)
        for pat in VENDOR_FAIL:
            if re.search(pat, plain, re.I): add("FAIL","competitor-or-vendor",i,plain)
        for pat in VENDOR_WARN:
            if re.search(pat, plain, re.I):
                add("WARN","supplier-framing",i,plain,
                    re.search(pat, plain, re.I).group(0).lower()); break
        masked = COMPOUND_OK.sub("COMPOUND", plain)
        for pat in HUMAN_FRAME:
            mm = re.search(pat, masked, re.I)
            if mm: add("WARN","human-framing",i,plain,mm.group(0).lower())

    doc = " ".join(full)
    if not re.search(r"research use only|for laboratory research use", doc, re.I):
        add("FAIL","missing-RUO-statement",-1,"(document level)")
    if re.search(r"\bover \$1[0-9]{2}\b", doc) and not re.search(r"over \$150", doc):
        add("WARN","shipping-threshold-mismatch",-1,"(document level)")
    return findings

src = open(sys.argv[1], encoding='utf-8').read()
meta, body = render.split_frontmatter(src)
blocks = render.parse_markdown(body)
# frontmatter prose is published too, so lint it alongside the body
for key in ("summary", "before", "after", "page_format", "audience", "goal", "edge"):
    if meta.get(key):
        blocks.append({"type": "p", "text": render.inline(str(meta[key]))})
f = lint(blocks)
fails = [x for x in f if x[0]=="FAIL"]
print(f"{sys.argv[1]}: {len(blocks)} blocks checked -> "
      f"{len(fails)} FAIL, {len(f)-len(fails)} WARN\n")
for sev, rule, i, sn, terms in f:
    loc = "doc" if i < 0 else f"block {i}"
    t = ("  terms: " + ", ".join(sorted(set(terms)))) if terms else ""
    print(f"[{sev}] {rule}  ({loc}){t}\n       {sn}\n")
sys.exit(1 if fails else 0)
