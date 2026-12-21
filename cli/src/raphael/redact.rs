//! Redaction (D018): removes secrets and e-mail addresses from chat text before anything is written to the
//! archive or the vault. Raphael's own code, so Raphael works without omp.

use std::collections::BTreeMap;
use std::sync::LazyLock;

use regex::Regex;

/// (kind, pattern). Earlier entries run first, so a private key block or a known token format is named before
/// the generic `password: value` rule sees it.
static RULES: LazyLock<Vec<(&'static str, Regex)>> = LazyLock::new(|| {
    [
        (
            "private-key",
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----",
        ),
        ("api-key", r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
        ("api-key", r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}"),
        ("token", r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
        ("token", r"\bgithub_pat_[A-Za-z0-9_]{30,}"),
        ("api-key", r"\bAKIA[0-9A-Z]{16}\b"),
        ("token", r"\bxox[abposr]-[A-Za-z0-9-]{10,}"),
        ("api-key", r"\bAIza[0-9A-Za-z_-]{35}"),
        ("token", r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"), // Telegram bot token
        (
            "token",
            r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
        ), // JWT
        ("token", r"(?i)\bbearer\s+[A-Za-z0-9._~+/-]{20,}=*"),
        (
            "email",
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}",
        ),
    ]
    .into_iter()
    .map(|(kind, p)| (kind, Regex::new(p).expect("redaction patterns compile")))
    .collect()
});

/// `password: hunter2`, `API_KEY="…"`, `token=…`: the name stays, the value goes.
static ASSIGNMENT: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(
        r#"(?i)\b((?:[a-z0-9]+[_-])*(?:password|passwd|pwd|secret|api[_-]?key|token|access[_-]?key)\b["']?\s*[:=]\s*)(["']?)([^\s"'`,;]{4,})"#,
    )
    .expect("assignment pattern compiles")
});

/// Text with every secret replaced by `[redacted:<kind>]`, and how many of each kind were removed.
pub fn redact(text: &str) -> (String, BTreeMap<&'static str, usize>) {
    let mut out = text.to_string();
    let mut counts: BTreeMap<&'static str, usize> = BTreeMap::new();
    for (kind, re) in RULES.iter() {
        let n = re.find_iter(&out).count();
        if n > 0 {
            *counts.entry(kind).or_default() += n;
            out = re
                .replace_all(&out, format!("[redacted:{kind}]"))
                .into_owned();
        }
    }
    let mut n = 0;
    out = ASSIGNMENT
        .replace_all(&out, |c: &regex::Captures| {
            if c[3].starts_with("[redacted:") {
                return c[0].to_string();
            }
            n += 1;
            format!("{}{}[redacted:secret]", &c[1], &c[2])
        })
        .into_owned();
    if n > 0 {
        *counts.entry("secret").or_default() += n;
    }
    (out, counts)
}

#[cfg(test)]
mod tests {
    use super::*;

    // Synthetic values only: shaped like real secrets, never real ones.
    #[test]
    fn api_keys_and_tokens() {
        let fake_ant = format!("sk-ant-api03-{}", "a1B2".repeat(10));
        let fake_gh = format!("ghp_{}", "Z9y8".repeat(9));
        let fake_tg = format!("123456789:{}", "AbC_d".repeat(7));
        let text = format!("key {fake_ant} and {fake_gh}, bot {fake_tg}, AKIAABCDEFGHIJKLMNOP.");
        let (out, counts) = redact(&text);
        assert_eq!(
            out,
            "key [redacted:api-key] and [redacted:token], bot [redacted:token], [redacted:api-key]."
        );
        assert_eq!(counts["api-key"], 2);
        assert_eq!(counts["token"], 2);
    }

    #[test]
    fn passwords_keep_their_name() {
        let (out, counts) =
            redact("password: hunter22\nDB_PASSWORD=\"s3cr3t!x\" and api_key = 'abcd1234'");
        assert_eq!(
            out,
            "password: [redacted:secret]\nDB_PASSWORD=\"[redacted:secret]\" and api_key = '[redacted:secret]'"
        );
        assert_eq!(counts["secret"], 3);
    }

    #[test]
    fn emails_bearer_jwt_and_private_keys() {
        let jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTYifQ.c2lnbmF0dXJlLXZhbHVl";
        let text = format!(
            "Mail ana.silva@example.org. Authorization: Bearer abcdefghijklmnopqrstuvwxyz012345\n{jwt}\n\
             -----BEGIN OPENSSH PRIVATE KEY-----\nb3BlbnNzaA==\n-----END OPENSSH PRIVATE KEY-----"
        );
        let (out, _) = redact(&text);
        assert_eq!(
            out,
            "Mail [redacted:email]. Authorization: [redacted:token]\n[redacted:token]\n[redacted:private-key]"
        );
    }

    #[test]
    fn ordinary_text_is_untouched() {
        let text =
            "The token bucket algorithm; a password manager; sk-learn is not a key; 10:30 meeting.";
        assert_eq!(redact(text).0, text);
    }
}
