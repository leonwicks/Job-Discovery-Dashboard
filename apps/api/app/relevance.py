import re
INCLUDE_PATTERNS=(r"\bartificial intelligence\b",r"\bai engineer\b",r"\bmachine learning\b",r"\bml engineer\b",r"\bdata scientist\b",r"\bdata science\b",r"\bapplied scientist\b",r"\bapplied ai\b",r"\bresearch engineer\b",r"\bmlops\b",r"\bml platform\b",r"\bml infrastructure\b")
EXCLUDE_PATTERNS=(r"\bsales\b",r"\baccount executive\b",r"\brecruit",r"\bmarketing\b",r"\bhr\b",r"\blegal\b")
def normalise_title(title:str)->str: return re.sub(r"\s+"," ",title.lower()).strip()
def is_candidate_title(title:str)->bool:
    value=normalise_title(title)
    return any(re.search(p,value) for p in INCLUDE_PATTERNS) and not any(re.search(p,value) for p in EXCLUDE_PATTERNS)
