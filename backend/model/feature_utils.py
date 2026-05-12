import re
from urllib.parse import urlparse


def extract_lexical_features(url: str) -> dict:
    parsed = urlparse(url if re.match(r"^https?://", url) else f"http://{url}")
    domain = parsed.netloc.lower()
    path = parsed.path.lower()
    query = parsed.query.lower()

    digits = sum(char.isdigit() for char in url)
    letters = sum(char.isalpha() for char in url)
    specials = sum(not char.isalnum() for char in url)

    suspicious_words = [
        "login",
        "verify",
        "secure",
        "account",
        "update",
        "password",
        "bank",
        "confirm",
        "signin",
        "billing",
        "wallet",
    ]

    tlds = [".ru", ".cn", ".tk", ".gq", ".ml", ".biz", ".top", ".xyz", ".click", ".info"]

    features = {
        "url_length": len(url),
        "domain_length": len(domain),
        "path_length": len(path),
        "query_length": len(query),
        "dot_count": url.count("."),
        "hyphen_count": url.count("-"),
        "slash_count": url.count("/"),
        "question_count": url.count("?"),
        "equal_count": url.count("="),
        "at_count": url.count("@"),
        "digit_count": digits,
        "letter_count": letters,
        "special_count": specials,
        "https_flag": int(url.lower().startswith("https://")),
        "ip_domain_flag": int(bool(re.match(r"^\d+\.\d+\.\d+\.\d+$", domain.split(":")[0]))),
        "suspicious_word_hits": sum(int(word in url.lower()) for word in suspicious_words),
        "suspicious_tld_flag": int(any(domain.endswith(tld) for tld in tlds)),
    }
    return features


def feature_vector(urls: list[str]) -> tuple[list[str], list[list[float]]]:
    rows = [extract_lexical_features(url) for url in urls]
    keys = list(rows[0].keys()) if rows else []
    matrix = [[row[key] for key in keys] for row in rows]
    return keys, matrix
