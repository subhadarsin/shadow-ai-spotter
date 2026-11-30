from src.detector import find_service, calculate_score

# A small catalog just for testing
CATALOG = [
    {"name": "Claude", "risk": "high", "sanctioned": False, "domains": ["claude.ai"]},
    {"name": "Copilot", "risk": "medium", "sanctioned": True, "domains": ["api.githubcopilot.com"]},
]


def test_exact_match():
    assert find_service("claude.ai", CATALOG)["name"] == "Claude"


def test_subdomain_match():
    assert find_service("www.claude.ai", CATALOG)["name"] == "Claude"


def test_messy_input():
    assert find_service("APP.Claude.AI ", CATALOG)["name"] == "Claude"


def test_lookalike_is_rejected():
    assert find_service("notclaude.ai", CATALOG) is None


def test_trick_domain_is_rejected():
    assert find_service("claude.ai.evil.com", CATALOG) is None


def test_approved_service_scores_zero():
    assert calculate_score(CATALOG[1], 5_000_000, 23) == 0


def test_big_upload_at_night_scores_high():
    # high risk (3) + big upload (2) + night (1) = 6
    assert calculate_score(CATALOG[0], 2_000_000, 22) == 6