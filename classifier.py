import re

RULES = [
    # --- fraudulent employer demanding money (NOT platform pricing) ---
    ("fake_scam_posting", 4, r"\bfake|\bfraud|\bfroud|\bfarud|\bscam|\bcheat|\bfarzi|\bjhoot|\bdhoka"),
    ("fake_scam_posting", 4, r"(pay|paid|charge|charg|asking|demand|deposit|fee|fees|registration|"
                             r"paisa|paise|rupay)\w*\s+(\w+\s+){0,4}"
                             r"(money|amount|\brs\b|rupees|₹|\d{3,}|paisa|paise)"),
    ("fake_scam_posting", 3, r"insurance|policy sell|\bmlm\b|commission|course|training fee|franchise|"
                             r"crypto|part.?time.{0,15}(scam|fake)"),
    ("fake_scam_posting", 3, r"(job|interview).{0,25}(not real|doesn.t exist|no such|false|fake)"),
    ("fake_scam_posting", 3, r"personal (detail|info|data).{0,20}(ask|demand|steal)|data.{0,10}sell"),

    # --- stale listings (SEEKER side) ---
    ("expired_posting", 4, r"expire|already (filled|closed|taken|hired)|old (job|post|vacancy)|"
                           r"outdated|stale|no longer (available|open)"),
    ("expired_posting", 3, r"(post|job|vacancy).{0,20}(delete|remove|close).{0,15}(bhul|forgot|not)"),
    ("expired_posting", 3, r"already applied.{0,25}(show|still)|position.{0,15}(filled|closed)"),

    # --- platform's own monetisation ---
    ("credits_pricing", 4, r"premium|subscri|paid version|paywall|upgrade.{0,20}(plan|pack)"),
    ("credits_pricing", 4, r"\bcredits?\b|\bcoins?\b|membership|renew|refund|\bplan\b.{0,15}(buy|cost)"),
    ("credits_pricing", 3, r"(waste|worth|lost).{0,25}(money|paid|\d{4,})|money.{0,15}(waste|back)"),
    ("credits_pricing", 3, r"free.{0,20}(nothing|useless|not|limit)|only.{0,10}paid"),

    # --- matching quality ---
    ("irrelevant_matches", 4, r"irrelevant|not relevant|unrelated|no match|not match|mismatch"),
    ("irrelevant_matches", 3, r"(other|different|far|another|outside)\s+(city|state|location|place|area)|"
                              r"\bradius\b|\bmiles?\b|\bkm\b.{0,15}(away|far)|location.{0,15}(wrong|not)"),
    ("irrelevant_matches", 3, r"only\s+\w+\s+(sector|jobs|field|type)|\d{2}%.{0,20}(insurance|sales|bpo)|"
                              r"same.{0,10}(job|type).{0,15}(again|repeat)"),
    ("irrelevant_matches", 3, r"(experience|salary|qualification|skill).{0,25}(not|doesn.t|don.t)\s*"
                              r"(match|suit|fit|relevant)"),
    ("irrelevant_matches", 3, r"filter.{0,25}(not work|useless|ignore|doesn.t)|"
                              r"cheap.{0,15}(job|categor)|low.{0,10}quality.{0,10}job"),

    # --- employer side silence ---
    ("recruiter_no_response", 4, r"no (response|reply|call|revert|answer|feedback)|"
                                 r"not (respond|reply|call|revert)"),
    ("recruiter_no_response", 3, r"never (call|contact|reply|revert|got)|"
                                 r"appl(y|ied|ication).{0,35}(nothing|no one|silence|ignore)"),
    ("recruiter_no_response", 3, r"ignore|no interview|not shortlist|shortlist.{0,20}(only|but)|"
                                 r"application.{0,20}(review|pending|stuck)"),
    ("recruiter_no_response", 3, r"(not|doesn.t|didn.t|no).{0,15}(help|use).{0,20}(get|find|getting).{0,10}job|"
                                 r"no job.{0,15}(found|got|till)"),

    # --- recruiter-side ---
    ("candidate_quality", 4, r"candidate.{0,30}(fake|not qualif|unqualif|irrelevant|wrong|"
                             r"don.t come|not come|not join|no show)"),
    ("candidate_quality", 3, r"(no show|noshow)|applicant.{0,20}(bad|fake|wrong)|"
                             r"resume.{0,20}(fake|duplicate|old)"),
    ("posting_tools", 4, r"post.{0,20}(job|vacancy|requirement).{0,30}"
                         r"(not|can.t|cannot|unable|difficult|problem|issue|error)"),
    ("posting_tools", 3, r"(job posting|posting job|hiring tool|dashboard).{0,25}"
                         r"(bad|worst|broken|useless|slow)"),

    # --- account & profile ---
    ("account_access", 4, r"\botp\b|log ?in|log ?out|sign ?in|password|"
                          r"account.{0,20}(block|ban|delet|suspend|disable)"),
    ("account_access", 3, r"can.?t (access|open|enter|login)|"
                          r"(number|mobile|email).{0,20}(not|already|can.t)\s*(regist|verif|accept)|"
                          r"verify.{0,15}(number|mobile|otp)"),
    ("profile_resume_flow", 4, r"resume|\bcv\b|profile.{0,25}(not|can.t|unable|lost|delet|updat|edit|"
                               r"chang|wrong|someone)"),
    ("profile_resume_flow", 3, r"upload.{0,15}(not|fail|error)|"
                               r"(verif|kyc).{0,20}(pending|stuck|not|fail)"),

    # --- app quality ---
    ("app_performance", 4, r"crash|hang|freez|\blag\b|stuck|force clos|not (open|load|install)"),
    ("app_performance", 3, r"\bbugs?\b|glitch|\bads?\b|advertisement|blank screen|"
                           r"slow|not (updat|refresh)|content.{0,20}not.{0,15}updat"),
    ("app_performance", 3, r"(app|ui|interface).{0,20}(not easy|difficult|confus|complicated|"
                           r"hard to use|poor design)"),

    # --- support ---
    ("support_service", 4, r"(support|customer care|helpline|service|team).{0,30}"
                           r"(no|not|worst|bad|poor|useless|never|zero)"),
    ("support_service", 3, r"no one (help|answer|respond)|rude|"
                           r"sales.{0,20}(call|pressure|force)|email.{0,20}no reply"),
]

CATS = sorted({c for c, _, _ in RULES}) + ["other"]

SEV3 = re.compile(r"money|paid|fraud|froud|scam|cheat|block|refund|₹|rs\.?\s*\d{3,}|paisa", re.I)
SEV1 = re.compile(r"notification|\bads?\b|slow|minor", re.I)
VENT = re.compile(r"^\W*(worst|bad|useless|third class|3rd class|waste|pathetic|very bad|"
                  r"not good|horrible|bakwas|bekar)\W*$", re.I)

def classify(text):
    t = str(text).lower()
    scores = {}
    for cat, w, pat in RULES:
        if re.search(pat, t):
            scores[cat] = scores.get(cat, 0) + w
    if not scores:
        return "other", 0.0
    best = max(scores.values())
    winners = [c for c, s in scores.items() if s == best]
    conf = min(1.0, best / 7) * (1.0 if len(winners) == 1 else 0.6)
    return sorted(winners)[0], round(conf, 2)

def severity(text, cat):
    t = str(text)
    if cat in ("fake_scam_posting", "credits_pricing") or SEV3.search(t):
        return 3
    if SEV1.search(t) and len(t.split()) < 15:
        return 1
    return 2

def actionable(text):
    return not bool(VENT.match(str(text).strip())) and len(str(text).split()) >= 6

def tag(text):
    cat, conf = classify(text)
    return {"category": cat, "confidence": conf,
            "severity": severity(text, cat), "actionable": actionable(text)}