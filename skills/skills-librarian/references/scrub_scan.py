#!/usr/bin/env python3
"""scrub_scan.py - deterministic, fail-closed scan for private data in skill text.

Stdlib only. Run it with:  python3 -I scrub_scan.py ...

Modes (exactly one):
  --diff FILE|-      unified diff; ONLY added lines are scanned
  --paths P [P ...]  files or folders; every line of every file counts as added

Options:
  --denylist FILE    one private term per line (# comments); matched
                     case-insensitively as a substring; a leading = means
                     whole word only. Keep this file OUTSIDE
                     any repo and outside the scanned paths.
  --allowlist FILE   lines of  path:LINE|*:kind:reason  (reason is mandatory)
  --hebrew flag|allow   Hebrew letters: report (default) or permit
  --non-ascii        also report any other non-ASCII letters (Cyrillic, Arabic, ...)
  --sf-ids           also report 15/18-character Salesforce-style record ids
                     (noisy: only for proposals that should contain no ids at all)
  --key-prefix P     extra ticket-key prefix that is allowed (repeatable)
  --allow-empty      an empty diff is fine (otherwise it is an error)
  --json             machine-readable report (still no matched values)

Output NEVER contains a matched value. Each hit is printed as
  <path>:<line> <kind>
(for the denylist: kind is denylist#<entry number>, never the term itself).

Exit codes: 0 = clean, 1 = at least one unresolved hit, 2 = error or anything
the scanner could not read or understand. Treat 2 exactly like 1: FAIL CLOSED.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

MAX_FILE_BYTES = 1_000_000

SAFE_KEY_PREFIXES = {
    "TICKET", "UX", "UTF", "ISO", "SHA", "MD", "RFC", "HTTP", "TLS", "AES",
    "RSA", "PKG", "API", "LWC", "CVE",
}

PRIVATE_HOST = (
    r"(?:localhost|127\.\d+\.\d+\.\d+|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+"
    r"|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+|169\.254\.\d+\.\d+"
    r"|[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:internal|local|lan|corp|intra|intranet|home|private|test|localhost)"
    r"|[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:my\.salesforce\.com|lightning\.force\.com|my\.site\.com|sandbox\.my\.salesforce-setup\.com|atlassian\.net|visualforce\.com)"
    r"|[A-Za-z0-9-]+)"  # single-label host (intranet name)
)

# (kind, compiled regex). Order is only for reporting.
PATTERNS = [
    ("email", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")),
    ("org-id", re.compile(r"(?<![A-Za-z0-9])00D[A-Za-z0-9]{12,15}(?![A-Za-z0-9])")),
    ("session-id", re.compile(r"00D[A-Za-z0-9]{12,15}![A-Za-z0-9._]{20,}")),
    ("account-id", re.compile(r"(?<![0-9])[0-9]{5,7}:[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}|(?<![0-9])[0-9]{5,7}:[0-9A-Za-z\-]{10,}")),
    ("internal-url", re.compile(r"(?i)\b[a-z][a-z0-9+.\-]*://(?:[^/\s@]+@)?" + PRIVATE_HOST + r"(?=[:/?#\s\"'<>)\]]|$)")),
    ("private-ip", re.compile(r"(?<![0-9.])(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})(?![0-9])")),
    ("local-path", re.compile(r"(?:/Users/[^/\s]+|/home/[^/\s]+|[A-Za-z]:\\Users\\[^\\\s]+)")),
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.eyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}")),
    ("aws-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
    ("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    ("api-key", re.compile(r"\b(?:sk|pk|rk)-[A-Za-z0-9_\-]{20,}")),
    ("sfdx-auth-url", re.compile(r"\bforce://[^\s]+")),
    ("bearer", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{20,}")),
    ("secret-assignment", re.compile(r"(?i)\b(?:password|passwd|secret|token|api[_\-]?key|client[_\-]?secret|consumer[_\-]?secret|private[_\-]?key)\b[\"']?\s*[:=]\s*[\"']?(?!<|\$|\{|%|your|example|changeme|xxx|\*\*\*|placeholder|none|null|true|false)[^\s\"',;]{8,}")),
    ("long-hex", re.compile(r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{40,}(?![0-9A-Fa-f])")),
    ("long-base64", re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{60,}={0,2}(?![A-Za-z0-9+/=])")),
    ("hidden-char", re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\u00ad]")),
    ("html-comment", re.compile(r"<!--")),
]
HEBREW = re.compile("[\u0590-\u05ff\ufb1d-\ufb4f]")
NON_ASCII_LETTER = re.compile("[^\x00-\x7f]")
TICKET_KEY = re.compile(r"\b([A-Z][A-Z0-9]{1,9})-(\d{1,6})\b")
SF_ID = re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z0-9]*[0-9])(?=[A-Za-z0-9]*[a-z])(?=[A-Za-z0-9]*[A-Z])[A-Za-z0-9]{15}(?:[A-Za-z0-9]{3})?(?![A-Za-z0-9])")


class ScanError(Exception):
    pass


def load_denylist(path):
    terms = []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for raw in fh:
                t = raw.strip()
                if not t or t.startswith("#"):
                    continue
                if t.startswith("="):
                    terms.append(re.compile(r"(?<!\w)" + re.escape(norm(t[1:].strip())) + r"(?!\w)"))
                else:
                    terms.append(norm(t))
    except (OSError, UnicodeError) as exc:
        raise ScanError("cannot read denylist: %s" % type(exc).__name__)
    if not terms:
        raise ScanError("denylist is empty (an empty denylist is treated as a mistake)")
    return terms


def norm(text):
    text = re.sub("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\u00ad]", "", text)
    return unicodedata.normalize("NFKC", text).casefold()


def load_allowlist(path):
    entries = set()
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for n, raw in enumerate(fh, 1):
                t = raw.strip()
                if not t or t.startswith("#"):
                    continue
                parts = t.split(":", 3)
                if len(parts) != 4 or not parts[3].strip() or not (parts[1] == "*" or parts[1].isdigit()):
                    raise ScanError("allowlist line %d invalid (need path:LINE|*:kind:reason, reason mandatory)" % n)
                entries.add((parts[0], parts[1], parts[2]))
    except (OSError, UnicodeError) as exc:
        raise ScanError("cannot read allowlist: %s" % type(exc).__name__)
    return entries


class Scanner:
    def __init__(self, a):
        self.hebrew = a.hebrew
        self.non_ascii = a.non_ascii
        self.sf_ids = a.sf_ids
        self.prefixes = SAFE_KEY_PREFIXES | {p.upper() for p in (a.key_prefix or [])}
        self.deny = load_denylist(a.denylist) if a.denylist else []
        self.allow = load_allowlist(a.allowlist) if a.allowlist else set()
        self.hits = []          # (path, line, kind)
        self.allowed = 0
        self.lines = 0
        self.files = set()

    def add(self, path, line, kind):
        key_exact, key_any = (path, str(line), kind), (path, "*", kind)
        if key_exact in self.allow or key_any in self.allow:
            self.allowed += 1
            return
        self.hits.append((path, line, kind))

    def scan_line(self, path, n, text):
        self.lines += 1
        self.files.add(path)
        kinds = set()
        for kind, rx in PATTERNS:
            if rx.search(text):
                kinds.add(kind)
        for m in TICKET_KEY.finditer(text):
            if m.group(1) not in self.prefixes:
                kinds.add("ticket-key")
        if self.hebrew == "flag" and HEBREW.search(text):
            kinds.add("hebrew")
        if self.non_ascii and any(ord(c) > 127 and c.isalpha() and not HEBREW.match(c) for c in text):
            kinds.add("non-ascii-letters")
        if self.sf_ids and SF_ID.search(text):
            kinds.add("sf-record-id")
        if self.deny:
            flat = norm(text)
            for i, term in enumerate(self.deny, 1):
                if (term.search(flat) if hasattr(term, "search") else term in flat):
                    kinds.add("denylist#%d" % i)
        for kind in sorted(kinds):
            self.add(path, n, kind)

    def scan_text_file(self, path, display):
        try:
            st = os.lstat(path)
        except OSError:
            self.add(display, 0, "unreadable")
            return
        if os.path.islink(path):
            self.add(display, 0, "symlink")
            return
        if st.st_size > MAX_FILE_BYTES:
            self.add(display, 0, "too-large")
            return
        if st.st_mode & 0o111:
            self.add(display, 0, "executable-bit")
        try:
            with open(path, "rb") as fh:
                data = fh.read()
        except OSError:
            self.add(display, 0, "unreadable")
            return
        if b"\x00" in data:
            self.add(display, 0, "binary")
            return
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            self.add(display, 0, "undecodable")
            return
        self.files.add(display)
        for n, line in enumerate(text.splitlines(), 1):
            self.scan_line(display, n, line)

    def scan_paths(self, paths):
        for p in paths:
            if os.path.isdir(p):
                for root, dirs, files in os.walk(p):
                    dirs[:] = sorted(d for d in dirs if d != ".git")
                    for f in sorted(files):
                        full = os.path.join(root, f)
                        self.scan_text_file(full, os.path.relpath(full, p) if len(paths) == 1 else full)
            elif os.path.exists(p) or os.path.islink(p):
                self.scan_text_file(p, os.path.basename(p) if len(paths) == 1 else p)
            else:
                raise ScanError("path does not exist")

    def scan_diff(self, stream):
        path, new_line, in_hunk = None, 0, False
        saw_any = False
        for raw in stream:
            saw_any = True
            line = raw.rstrip("\n").rstrip("\r")
            if line.startswith("diff --git "):
                m = re.match(r"diff --git a/(.*) b/(.*)$", line)
                path = m.group(2) if m else "<unparsed-path>"
                in_hunk = False
                if not m:
                    self.add(path, 0, "unparsed-diff-header")
                continue
            if not in_hunk:
                if line.startswith("+++ "):
                    p = line[4:]
                    if p != "/dev/null":
                        path = p[2:] if p.startswith("b/") else p
                    continue
                if line.startswith("new file mode 120000") or line.startswith("new mode 120000"):
                    self.add(path or "<unknown>", 0, "symlink")
                elif re.match(r"(new file mode|new mode) 100[75]55", line) or line.startswith("new file mode 100755") or line.startswith("new mode 100755"):
                    self.add(path or "<unknown>", 0, "executable-bit")
                elif line.startswith("Binary files ") or line.startswith("GIT binary patch"):
                    self.add(path or "<unknown>", 0, "binary")
                elif line.startswith("rename to ") or line.startswith("copy to "):
                    self.lines += 1
                    self.scan_line(path or "<unknown>", 0, line.split(" to ", 1)[1])
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
            if m:
                new_line, in_hunk = int(m.group(1)), True
                continue
            if not in_hunk:
                continue
            if line.startswith("+"):
                self.scan_line(path or "<unknown>", new_line, line[1:])
                new_line += 1
            elif line.startswith("-") or line.startswith("\\"):
                continue
            else:
                new_line += 1
        return saw_any


def main(argv):
    ap = argparse.ArgumentParser(description="Fail-closed scrub scan. Never prints matched values.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--diff", metavar="FILE|-")
    g.add_argument("--paths", nargs="+")
    ap.add_argument("--denylist")
    ap.add_argument("--allowlist")
    ap.add_argument("--hebrew", choices=["flag", "allow"], default="flag")
    ap.add_argument("--non-ascii", action="store_true")
    ap.add_argument("--sf-ids", action="store_true")
    ap.add_argument("--key-prefix", action="append")
    ap.add_argument("--allow-empty", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    sc = Scanner(a)
    if a.diff is not None:
        try:
            if a.diff == "-":
                saw = sc.scan_diff(sys.stdin)
            else:
                with open(a.diff, "r", encoding="utf-8", errors="strict") as fh:
                    saw = sc.scan_diff(fh)
        except (OSError, UnicodeError) as exc:
            raise ScanError("cannot read diff: %s" % type(exc).__name__)
        if not saw and not a.allow_empty:
            raise ScanError("diff is empty (use --allow-empty if that is expected)")
    else:
        sc.scan_paths(a.paths)
        if not sc.files and not sc.hits and not a.allow_empty:
            raise ScanError("no files scanned")

    counts = {}
    for _, _, k in sc.hits:
        k = "denylist" if k.startswith("denylist#") else k
        counts[k] = counts.get(k, 0) + 1
    if a.json:
        print(json.dumps({
            "status": "FAIL" if sc.hits else "CLEAN",
            "lines_scanned": sc.lines, "files_scanned": len(sc.files),
            "allowlisted": sc.allowed,
            "hits": [{"file": p, "line": l, "kind": k} for p, l, k in sc.hits],
            "counts": counts}, indent=2))
    else:
        for p, l, k in sc.hits:
            print("%s:%s %s" % (p, l, k))
        print("%s: %d hit(s) %s; %d line(s) in %d file(s) scanned; %d allowlisted"
              % ("SCAN FAILED" if sc.hits else "SCAN CLEAN", len(sc.hits),
                 dict(sorted(counts.items())) if counts else "", sc.lines, len(sc.files), sc.allowed))
    return 1 if sc.hits else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except ScanError as exc:
        print("SCAN ERROR (treat as failed): %s" % exc, file=sys.stderr)
        sys.exit(2)
    except SystemExit:
        raise
    except BaseException as exc:  # fail closed on anything unexpected; never echo data
        print("SCAN ERROR (treat as failed): unexpected %s" % type(exc).__name__, file=sys.stderr)
        sys.exit(2)
