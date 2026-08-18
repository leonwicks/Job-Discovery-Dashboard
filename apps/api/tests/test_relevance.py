from app.relevance import is_candidate_title, normalise_title
def test_role_filter_retains_target_roles():
    assert is_candidate_title("Senior Machine Learning Engineer")
    assert is_candidate_title("Applied Scientist, Generative AI")
def test_role_filter_rejects_obvious_false_positives():
    assert not is_candidate_title("Senior Account Executive")
    assert not is_candidate_title("Data Entry Specialist")
def test_title_normalisation(): assert normalise_title("  ML   Engineer ") == "ml engineer"
