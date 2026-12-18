# Scrub patterns (generic)

`scrub_scan.py` implements this list. Run it with the interpreter in isolated mode:

```bash
# files or folders: every line counts as added
python3 -I scrub_scan.py --paths <folder> --denylist <private-denylist> [--allowlist <file>] [--non-ascii] [--sf-ids]

# a proposal or PR: only added lines are scanned
git diff <base>..<head> -- skills/ > <librarian-home>/change.diff
python3 -I scrub_scan.py --diff <change.diff> --denylist <private-denylist> --non-ascii
```

Exit codes: `0` clean, `1` hits, `2` error. Treat 1 and 2 the same: the text does not leave the private track.

## Output contract

One line per hit: `<path>:<line> <kind>`, then a summary line with counts by kind. The matched text is never printed, the denylist term is never printed (kind is `denylist#<entry number>`). Read the hit by opening the file at that line yourself.

## Kinds

| Kind | What it catches |
|---|---|
| `email` | Email addresses |
| `org-id` | Salesforce org id shape: `00D` followed by 12 to 15 letters or digits |
| `session-id` | Org id followed by `!` and a long token |
| `account-id` | Ticket-system account ids of the form digits, colon, long hex or uuid-like string |
| `internal-url` | URLs whose host is localhost, a private address, a single-label intranet name, an internal-looking suffix (`.internal`, `.local`, `.lan`, `.corp`), or a vendor tenant host (sandbox, lightning, ticket-system cloud) |
| `private-ip` | Addresses in the private ranges |
| `local-path` | Home-folder paths for macOS, Linux, Windows |
| `private-key` | PEM private key headers |
| `jwt` | Three-part JSON web tokens |
| `aws-key`, `github-token`, `slack-token`, `api-key` | Common key prefixes |
| `sfdx-auth-url` | CLI auth URLs with an embedded refresh token |
| `bearer` | `Bearer` followed by a long token |
| `secret-assignment` | A word like password, secret, token, or key followed by `=` or `:` and a real-looking value (placeholders such as `<...>`, `${...}`, `your...`, `example...` are skipped) |
| `long-hex`, `long-base64` | 40+ hex digits, 60+ base64 characters (possible keys or encoded payloads) |
| `hidden-char` | Zero-width, bidirectional control, soft hyphen, byte order mark |
| `html-comment` | An HTML comment opener (hidden text; legitimate in XML examples: allowlist those) |
| `ticket-key` | Letters, a hyphen, digits (project key shape). Allowed: `TICKET-123`, `UX-n`, and common standards prefixes (UTF, ISO, SHA, RFC, ...). Add more with `--key-prefix` |
| `hebrew` | Hebrew letters. Default: flagged. `--hebrew allow` for a skill that deliberately shows a translation example |
| `non-ascii-letters` | With `--non-ascii`: letters of any other non-ASCII script |
| `sf-record-id` | With `--sf-ids`: 15 or 18 character mixed-case ids. Noisy; use on proposals that should contain no ids |
| `denylist#N` | A term from the private denylist (case-insensitive, Unicode-normalised, invisible characters removed first) |
| `symlink`, `executable-bit`, `binary`, `undecodable`, `too-large`, `unreadable` | File-level blocks: such files are never scanned as text and never pass |
| `unparsed-diff-header` | A diff the scanner could not understand |

## The private denylist

One term per line, `#` for comments. A plain term matches as a substring, so a short name (for example a three-letter first name) also matches inside longer words. Prefix a term with `=` to match whole words only. Put here: people's names (first and last), your organisation and its aliases, org aliases and usernames, customer, municipality, or resident terms, internal system and host names, project code names, ticket-project prefixes. Keep the file outside every repository, never print it, review it when people or customers change. An unreadable or empty denylist is an error, not "no terms".

## Allowlist

`path:LINE:kind:reason`, or `path:*:kind:reason`. The reason is mandatory (the file is rejected without it). The human approves each entry once; the librarian does not add entries by itself. Typical legitimate entries: XML examples that contain an HTML comment, and the scanner's own pattern source. Keep the allowlist small and reviewed; a broad `*` entry on a content file defeats the scan.

## What a scan cannot see

Meaning. A distinctive incident story, an unusual object name, or a description that points at one customer has no pattern. That is why the model-based question ("does this identify someone without a keyword?") and the human read of the final diff stay mandatory. The model may add a block; it may never lift one.

## Extending

Add a pattern to `PATTERNS` in the script, add a row to the table above, and add a dirty test line. Never loosen a pattern to silence one hit: allowlist that single line with a reason instead.
