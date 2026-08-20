import os, json, re
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
MODEL = "claude-sonnet-4-6"

TAXONOMY = """
fake_scam_posting     - fraudulent employer; job doesn't exist; asked candidate for money
                        (registration fee, deposit, training charge); MLM/commission trap;
                        posting is actually a course/insurance sales pitch
irrelevant_matches    - jobs shown don't match role, salary, experience or location sought;
                        one sector dominates results
recruiter_no_response - applied and never heard back; employer never called; application ignored
credits_pricing       - the PLATFORM's own charges: premium/subscription, credits, coins,
                        paid and got no value, refund refused
app_performance       - crashes, slow, hangs, bugs, ads, broken UI
posting_tools         - job posting or search/filter tools broken or missing (recruiter side)
account_access        - login, OTP, password, account blocked or deleted
profile_resume_flow   - resume upload fails, profile edits lost, verification stuck
support_service       - support unresponsive, sales pressure, rude staff
candidate_quality     - (recruiter side) applicants unqualified, fake profiles, no-shows
other                 - genuinely none of the above
"""

SYSTEM = f"""You classify negative app-store reviews of Indian job platforms.

CATEGORIES:
{TAXONOMY}

KEY RULE: if a FRAUDULENT EMPLOYER demanded money from a jobseeker, that is
fake_scam_posting. If the PLATFORM charged for its own premium features, that is
credits_pricing. Do not confuse these.

For each review return:
  id          - the id given
  category    - exactly one code from the list
  severity    - 1 minor annoyance, 2 real friction, 3 blocked/lost money/harmed
  jtbd        - the job the user was trying to do, max 8 words
  actionable  - true if it names a specific fixable problem, false if pure venting
  confidence  - 0.0 to 1.0

Return ONLY a JSON array. No prose, no markdown fences."""

def tag_batch(items):
    payload = "\n\n".join(f"id: {i['id']}\nreview: {i['text'][:900]}" for i in items)
    r = client.messages.create(
        model=MODEL, max_tokens=3000, system=SYSTEM,
        messages=[{"role": "user", "content": payload}],
    )
    raw = r.content[0].text.strip()
    raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
    return json.loads(raw), r.usage