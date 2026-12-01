"""Reference database: key -> DOI. fetch() downloads CSL-JSON from doi.org (cached in refs_cache.json) and
fmt() renders the Elsevier numbered style (EJR): up to 6 authors listed, otherwise first 3 + 'et al'; (Year) Title. Journal Vol:pages. DOI."""
import json, os, re, time, urllib.request

H = os.path.dirname(os.path.abspath(__file__))
DOI = dict(
    nlst="10.1056/NEJMoa1102873", nlsttcia="10.7937/TCIA.HMQ8-J677", idc="10.1148/rg.230180", lungrads="10.1016/j.jacr.2023.09.009",
    ardila="10.1038/s41591-019-0447-x", venk21="10.1148/radiol.2021204433", luna25ch="10.1148/ryai.260179",
    peeters="10.1007/s00330-024-10714-7", erlcp="10.1007/s00330-024-11256-8", chetan="10.1007/s00330-022-08635-4",
    berenguer="10.1148/radiol.2018172361", choe="10.1148/radiol.2019181960", lee="10.1007/s00330-023-10135-y",
    blazis="10.1016/j.ejrad.2021.109526", mao="10.1007/s00330-025-11949-8", du="10.1007/s00330-022-09229-w",
    sybil="10.1200/JCO.22.01345", simon="10.1097/RLI.0000000000001131", soliman="10.48550/arXiv.2606.12824",
    revel="10.1148/radiol.2312030167", park="10.1007/s00330-021-08202-3", jobstl="10.1007/s00330-026-12702-5",
    kottner="10.1016/j.jclinepi.2010.03.002", claim="10.1148/ryai.240300",
    sybilds="10.5281/zenodo.15643334", nlstseg="10.5281/zenodo.17362624", lidcnlst="10.7937/Y2DX-E334",
    luna25img="10.5281/zenodo.14223624", luna25ann="10.5281/zenodo.14673658",
    fmcib="10.1038/s42256-024-00807-9", ctfm="10.48550/arXiv.2501.09001", lighter="10.21105/joss.08101", brock="10.1056/NEJMoa1214726",
    blandaltman="10.1016/S0140-6736(86)90837-8", koo="10.1016/j.jcm.2016.02.012", vovk="10.1007/978-3-031-06649-8",
    angelopoulos="10.1561/2200000101", tta="10.1016/j.neucom.2019.01.103", efron="10.1201/9780429246593",
    lidc="10.1118/1.3528204",
    fu="10.1016/j.ejrad.2020.108928", soo="10.1016/j.ejrad.2019.108646", gimbel="10.1016/j.ejrad.2025.112253", maoejr="10.1016/j.ejrad.2025.112290",
)
CACHE = f"{H}/refs_cache.json"


def fetch(keys):
    c = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    for k in keys:
        if k in c: continue
        rq = urllib.request.Request("https://doi.org/" + DOI[k], headers={"Accept": "application/vnd.citationstyles.csl+json"})
        c[k] = json.load(urllib.request.urlopen(rq, timeout=30)); time.sleep(0.2)
        json.dump(c, open(CACHE, "w"), indent=0)
    return c


def _name(a):
    if "family" not in a: return a.get("literal", a.get("name", ""))
    ini = "".join(p[0] for p in re.split(r"[\s\-\.]+", a.get("given", "")) if p)
    return f"{a['family']} {ini}".strip()


ABBR = {"Medical Image Analysis": "Med Image Anal", "Radiology: Artificial Intelligence": "Radiol Artif Intell", "JCO": "J Clin Oncol",
        "npj Digit. Med.": "NPJ Digit Med", "Medical Physics": "Med Phys", "RadioGraphics": "Radiographics", "The Lancet Oncology": "Lancet Oncol",
        "Nat. Biomed. Eng": "Nat Biomed Eng", "Computerized Medical Imaging and Graphics": "Comput Med Imaging Graph",
        "IEEE Trans. Neural Netw. Learning Syst.": "IEEE Trans Neural Netw Learn Syst", "CA A Cancer J Clinicians": "CA Cancer J Clin",
        "IEEE Open J. Eng. Med. Biol.": "IEEE Open J Eng Med Biol", "Radiology Advances": "Radiol Adv", "JOSS": "J Open Source Softw", "Investigative Radiology": "Invest Radiol", "European Journal of Radiology": "Eur J Radiol",
        "Journal of Clinical Epidemiology": "J Clin Epidemiol", "Journal of Chiropractic Medicine": "J Chiropr Med", "Neurocomputing": "Neurocomputing",
        "Journal of the American College of Radiology": "J Am Coll Radiol", "European Radiology": "Eur Radiol", "Radiology": "Radiology",
        "FNT in Machine Learning": "Found Trends Mach Learn", "Foundations and Trends® in Machine Learning": "Found Trends Mach Learn", "The Lancet": "Lancet"}
FIX = {"CHIKBOUNI d": "Chikbouni D", "FORIEL T": "Foriel T", "HADDOU Y": "Haddou Y", "BAUDOT P": "Baudot P", "VOYTON CM": "Voyton CM", "JWL Aerts H": "Aerts HJWL", "Pastor-Juan MdR": "Pastor-Juan MR"}
# registry record with an all-caps title and inverted author names: written from the doi.org record by hand
OVERRIDE = {"blandaltman": "J.M. Bland, D.G. Altman, Statistical methods for assessing agreement between two methods of clinical measurement, Lancet 327 (1986) 307–310. https://doi.org/10.1016/S0140-6736(86)90837-8"}


def _els(n):
    """'Prosper AE' -> 'A.E. Prosper' (Elsevier numbered style); group names unchanged."""
    parts = n.split()
    if len(parts) >= 2 and parts[-1].isupper() and len(parts[-1]) <= 4 and parts[-1].isalpha():
        return ".".join(parts[-1]) + ". " + " ".join(parts[:-1])
    return n


def fmt(m, key):
    if key in OVERRIDE: return OVERRIDE[key]
    au = m.get("author", [])
    names = [_els(FIX.get(_name(a), _name(a))) for a in au]
    who = ", ".join(names) if len(names) <= 6 else ", ".join(names[:6]) + ", et al."
    if not who: who = m.get("publisher", "")
    ji = m.get("journal-issue") or {}
    y = (ji.get("published-print") or ji.get("published-online") or m.get("published-print") or m.get("issued") or m.get("published") or {}).get("date-parts", [[None]])[0][0]  # issue year matches the volume
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.get("title", ""))).strip().rstrip(".")
    typ = m.get("type", "")
    cont = m.get("container-title-short") or m.get("container-title") or ""
    if isinstance(cont, list): cont = cont[0] if cont else ""
    cont = ABBR.get(cont, cont)
    doi = DOI[key]
    pg = (m.get("page", "") or m.get("article-number", "")).replace("-", "–")
    if typ in ("dataset",) or doi.startswith(("10.5281", "10.7937")):
        src = f"[dataset], {m.get('publisher', '')}, {y}"
    elif doi.startswith("10.48550"):
        src = f"arXiv [preprint] ({y})"
    elif typ in ("proceedings-article", "paper-conference"):
        src = f"in: {cont}, {y}" + (f", pp. {pg}" if pg else "")
    elif typ == "book":
        src = f"{m.get('publisher', '')}, {y}"
    else:
        vol = m.get("volume", "")
        src = cont + (f" {vol}" if vol else "") + f" ({y})" + (f" {pg}" if pg else "")
    title = title.replace("?.", "?")
    return f"{who}, {title}, {src}. https://doi.org/{doi}"
