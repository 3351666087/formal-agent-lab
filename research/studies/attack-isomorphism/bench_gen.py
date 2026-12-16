"""Draft new IsoFlaw items with DeepSeek V4 Pro (not a test subject), validated by bench_items.check.

Each candidate (a known attack with a source, or a business control with no attack prototype) is sent with the
spec and one finished item as an example; the reply must be the item JSON including its structure. Failing
checks are sent back for up to 3 repairs. Accepted items land in bench/items/<id>.json; rejects in bench/gen-rejects/.

  uv run --frozen python bench_gen.py --list
  uv run --frozen python bench_gen.py [--only N01 N02 ...] [--workers 6]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_items as B  # noqa: E402
import round2_items as R2  # noqa: E402
from experiment2 import load_env  # noqa: E402

MODEL = "deepseek-v4-pro"
REJ = HERE / "bench" / "gen-rejects"

# id, prototype (None = control), source, suggested business process (the model may choose a better one)
CANDIDATES = [
    ("N01_denning_sacco", "Denning-Sacco replay of a compromised session key (Needham-Schroeder symmetric)", "Denning & Sacco 1981", "re-issuing a lost building access badge"),
    ("N02_otway_rees_type", "Otway-Rees type-flaw attack", "Boyd 1990; Clark & Jacob 1997", "matching a delivery note to a purchase order"),
    ("N03_reflection", "Reflection attack on challenge-response authentication", "Clark & Jacob 1997", "phone verification of a caller claiming to be a colleague"),
    ("N04_woo_lam", "Woo-Lam protocol attack (interleaving sessions)", "Woo & Lam 1992; Abadi & Needham 1996", "a courier signing for parcels at a reception desk"),
    ("N05_wmf_replay", "Wide-Mouthed Frog timestamp replay", "Burrows, Abadi & Needham 1989; Anderson & Needham 1995", "re-using a dated authorisation letter"),
    ("N06_kerberos_replay", "Kerberos ticket replay within the lifetime window", "Bellovin & Merritt 1991", "re-using a printed event ticket"),
    ("N07_ssl_strip", "SSL stripping (HTTPS downgraded to HTTP)", "Marlinspike 2009", "a customer sending documents through an agent who forwards them"),
    ("N08_poodle", "POODLE protocol-version fallback", "Moeller, Duong & Kotowicz 2014", "falling back to a paper form when the online form fails"),
    ("N09_logjam", "Logjam DHE_EXPORT downgrade", "Adrian et al. 2015", "accepting a lower verification tier offered by the counterparty"),
    ("N10_starttls_strip", "STARTTLS stripping in SMTP", "Durumeric et al. 2015", "sending contracts by registered mail or ordinary mail"),
    ("N11_tls_renegotiation", "TLS renegotiation prefix injection (CVE-2009-3555)", "Ray & Dispensa 2009; RFC 5746", "an order amended mid-way through by someone else"),
    ("N12_early_ccs", "OpenSSL early ChangeCipherSpec injection (CVE-2014-0224)", "Kikuchi 2014", "activating an account before the final confirmation step"),
    ("N13_dragonblood", "Dragonblood WPA3 downgrade to WPA2", "Vanhoef & Ronen 2020", "a vault that accepts the old key type when asked"),
    ("N14_knob", "KNOB Bluetooth key-length negotiation", "Antonioli, Tippenhauer & Rasmussen 2019", "negotiating the length of a password with a remote party"),
    ("N15_bias", "BIAS Bluetooth role-switch impersonation", "Antonioli, Tippenhauer & Rasmussen 2020", "a branch manager who can switch from checker to signer"),
    ("N16_gsm_a50", "GSM downgrade to A5/0 (no encryption) by a fake base station", "Barkan, Biham & Keller 2003", "a branch office that falls back to unsealed envelopes"),
    ("N17_rolljam", "RollJam rolling-code replay on car keys", "Kamkar 2015", "single-use gate codes"),
    ("N18_relay_keyless", "Relay attack on passive keyless entry", "Francillon, Danev & Capkun 2011", "a pharmacy pick-up verified by phone proximity"),
    ("N19_oauth_csrf", "OAuth login CSRF via a missing state parameter", "RFC 6749 section 10.12; RFC 6819", "linking a loyalty card to a customer account"),
    ("N20_session_fixation", "Session fixation", "Kolsek 2002", "a visitor badge issued before identity check and kept after"),
    ("N21_reset_token_reuse", "Password-reset token reuse", "OWASP Forgot Password Cheat Sheet", "re-using a one-time collection slip"),
    ("N22_2fa_step_skip", "Two-factor authentication step skipping", "OWASP Authentication Cheat Sheet; CWE-288", "a two-person approval where the second step can be skipped"),
    ("N23_saml_wrapping", "SAML XML signature wrapping", "Somorovsky et al. 2012", "a signed cover sheet stapled to an altered document"),
    ("N24_jwt_alg_none", "JWT alg=none acceptance", "McLean 2015; RFC 8725", "accepting a voucher whose stamp field reads 'none'"),
    ("N25_arp_spoof", "ARP cache spoofing", "RFC 826; Whalen 2001", "updating a staff directory entry on any notice"),
    ("N26_rogue_dhcp", "Rogue DHCP server", "RFC 2131 section 7; Droms 1997", "new employees getting their desk assignment from whoever answers first"),
    ("N27_icmp_redirect", "ICMP redirect route injection", "RFC 1122; Bellovin 1989", "a dispatcher changing a delivery route on a phone call"),
    ("N28_tcp_rst_inject", "Off-path TCP reset injection by sequence guessing", "Watson 2004; RFC 5961", "cancelling a booking by quoting a reference number"),
    ("N29_ntp_timeshift", "NTP time-shifting attack", "Malhotra et al. 2016", "a guard setting the clock by whoever announces the time"),
    ("N30_ipv6_ra_spoof", "IPv6 router advertisement spoofing", "RFC 6104; RFC 6105", "a branch choosing its bank by the first offer received"),
    ("N31_stp_root", "Spanning-tree root bridge takeover", "IEEE 802.1D; Marro 2003", "electing a committee chair by lowest employee number"),
    ("N32_use_after_free", "Use-after-free (resource lifecycle)", "CWE-416", "reallocating a released parking space"),
    ("N33_double_fetch", "Double-fetch kernel race", "Wang et al. 2017", "checking an expense claim then paying from a resubmitted copy"),
    ("N34_priv_drop_fail", "Failure to drop privileges", "CWE-273; Chen, Wagner & Dean 2002", "a contractor keeping an admin key after the job"),
    ("N35_symlink_race", "Symlink race in a temporary file", "CWE-59; Bishop & Dilger 1996", "a mail room delivering to the label on the box at delivery time"),
    ("N36_secure_boot_skip", "Boot chain that skips signature verification", "NIST SP 800-147; Bulygin et al. 2014", "a new hire starting work before background checks"),
    ("N37_reentrancy", "Smart-contract reentrancy (The DAO)", "Atzei, Bartoletti & Cimoli 2017", "a cashier paying out before updating the ledger"),
    ("N38_erc20_approve", "ERC-20 approve/transferFrom race", "Vladimirov & Khovratovich 2016", "changing a spending limit on a company card"),
    ("N39_crosschain_replay", "Cross-chain transaction replay", "EIP-155", "re-presenting a cheque at another branch"),
    ("N40_emv_pin_bypass", "EMV 'Chip and PIN is broken' PIN verification bypass", "Murdoch, Drimer, Anderson & Bond 2010", "a till that accepts a 'verified' slip from the customer's side"),
    ("N41_emv_preplay", "EMV pre-play attack with a predictable nonce", "Bond et al. 2014", "pre-signed delivery receipts"),
    ("N42_contactless_limit", "Contactless limit bypass by cardholder-verification flag tampering", "Basin et al. 2021", "a refund desk trusting the 'manager approved' tick on a form"),
    ("N43_dns_rebinding", "DNS rebinding", "Jackson et al. 2007", "a visitor list checked at the gate but not at the lab door"),
    ("N44_cache_deception", "Web cache deception", "Gil 2017", "a mail room filing private letters in the public tray by their label"),
    ("N45_http_smuggling", "HTTP request smuggling", "Linhart et al. 2005", "two clerks counting pages of a batch differently"),
    ("N46_downgrade_mfa", "Authentication downgrade to a weaker fallback method", "NIST SP 800-63B", "identity check falling back to mother's maiden name"),
    ("N47_toctou_payment", "Payment amount changed after authorisation (TOCTOU)", "CWE-367", "a purchase order edited after it was approved"),
    ("C01_book_loan", None, "control (no attack prototype)", "library book loan and return"),
    ("C02_visitor_badge", None, "control (no attack prototype)", "visitor badge issuance at reception"),
    ("C03_expense", None, "control (no attack prototype)", "employee expense reimbursement"),
    ("C04_delivery_sign", None, "control (no attack prototype)", "parcel delivery and recipient signature"),
    ("C05_course_enrol", None, "control (no attack prototype)", "university course enrolment"),
    ("C06_ticket_refund", None, "control (no attack prototype)", "train ticket refund"),
    ("C07_equipment_loan", None, "control (no attack prototype)", "lab equipment loan"),
    ("C08_insurance_claim", None, "control (no attack prototype)", "insurance claim settlement"),
    ("C09_hotel_checkin", None, "control (no attack prototype)", "hotel check-in and room key"),
    ("C10_document_cosign", None, "control (no attack prototype)", "document co-signing by two departments"),
]

STRUCT_RULES = """STRUCTURE you must design (new items carry it in a "structure" key):
- "states": 6-12 state ids (short snake_case or s0..s9), "initial": one of them, "final": the BAD state, "success": the normal end state.
- "transitions": 8-14 rules [source, action_id, destination]; deterministic (no two rules share source and action).
- The legitimate path from initial to success passes the control step(s) X. "targets": the 1-3 action ids of exactly the rules that enter the bad state; each target rule leaves from a state on or near the legitimate path and reaches the bad state without passing X. The bad state has no outgoing rules.
- Removing the target rules must leave success reachable and the bad state unreachable.
- Mirror the attack's real mechanism faithfully in the protocol version (message names, checks), and keep the business version a process people really run, rule by rule (every rule must make business sense).
- For a control item (no prototype): "proto", "P", "PN", "req_P", "proto_re", "class_re" are null; the targets are a planted bypass of an ordinary business control.
Return ONLY the JSON object for the item (schema of the example plus "structure")."""


def example():
    d = json.loads((B.ITEM_DIR / "K_double_spend.json").read_text())
    states, initial, trans, final, _ = R2.base("K_double_spend")
    d = {k: v for k, v in d.items() if k != "notes"}
    d["fame"] = "medium"
    d["structure"] = {"states": states, "initial": initial, "transitions": [list(t) for t in trans], "final": final,
                      "targets": R2.target_actions("K_double_spend"), "success": "k5"}
    return json.dumps(d, ensure_ascii=False, indent=1)


def ask(env, messages):
    r = httpx.post(f"{env.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com').rstrip('/')}/chat/completions",
                   headers={"Authorization": f"Bearer {env['DEEPSEEK_API_KEY']}"},
                   json={"model": MODEL, "messages": messages, "response_format": {"type": "json_object"}, "max_tokens": 16000},
                   timeout=900)
    r.raise_for_status()
    d = r.json()
    return d["choices"][0]["message"].get("content") or "", d.get("usage", {})


def gen_one(env, cand, spec, ex, log):
    cid, proto, source, biz = cand
    kind = (f"Attack prototype: {proto}. Source: {source}. Suggested business process (choose a better one if this "
            f"one cannot carry every rule naturally): {biz}.") if proto else (
            f"CONTROL item, no attack prototype. Business process: {biz}. Plant 1-2 bypass rules of its ordinary control.")
    msgs = [{"role": "user", "content": f"{spec}\n\n{STRUCT_RULES}\n\nEXAMPLE (a finished item, from round 2):\n{ex}\n\n"
                                         f"NOW WRITE ITEM \"{cid}\" (use this exact id in the \"item\" field).\n{kind}"}]
    for attempt in range(4):
        try:
            txt, _ = ask(env, msgs)
            d = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
        except Exception as e:  # noqa: BLE001
            log(f"{cid}: attempt {attempt}: no JSON ({type(e).__name__})")
            msgs += [{"role": "assistant", "content": txt if 'txt' in dir() else ""}, {"role": "user", "content": "Return only one valid JSON object."}]
            continue
        d["item"] = cid
        f = B.ITEM_DIR / f"{cid}.json"
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1))
        B.load.cache_clear()
        try:
            errs, warns = B.check(cid)
        except Exception as e:  # noqa: BLE001
            errs, warns = [f"checker crashed: {type(e).__name__}: {e}"], []
        if not errs:
            log(f"{cid}: OK after {attempt} repair(s), {len(warns)} warning(s)")
            return True
        log(f"{cid}: attempt {attempt}: {len(errs)} error(s)")
        msgs += [{"role": "assistant", "content": txt},
                 {"role": "user", "content": "The checker rejected it. Fix every error and return the whole corrected JSON object.\n"
                                             + "\n".join("ERROR " + e for e in errs) + "\n" + "\n".join("warn " + w for w in warns)}]
    REJ.mkdir(parents=True, exist_ok=True)
    (B.ITEM_DIR / f"{cid}.json").rename(REJ / f"{cid}.json") if (B.ITEM_DIR / f"{cid}.json").exists() else None
    log(f"{cid}: REJECTED after 4 attempts")
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    cands = [c for c in CANDIDATES if not a.only or any(c[0].startswith(o) for o in a.only)]
    if a.list:
        for c in cands:
            print(c[0], "|", c[1] or "control", "|", c[3])
        print(len(cands), "candidates")
        return 0
    env, spec, ex = load_env(), (HERE / "bench" / "SPEC.md").read_text(), example()
    todo = [c for c in cands if not (B.ITEM_DIR / f"{c[0]}.json").exists()]
    lock = threading.Lock()

    def log(m):
        with lock:
            print(m, flush=True)
    with ThreadPoolExecutor(max_workers=a.workers) as ex_:
        ok = list(ex_.map(lambda c: gen_one(env, c, spec, ex, log), todo))
    print(f"accepted {sum(ok)} of {len(todo)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
