"""Extra tests to verify search results without hitting Gemini generate API."""

import handbook_search


def test_meal_question_finds_fin_001_in_top_results():
    """Verify that searching for meal limits finds FIN-001."""
    results = handbook_search.search("What is my meal limit?")
    
    # Should return up to 5 results
    assert len(results) <= 5
    assert len(results) > 0
    
    # FIN-001 should be in the top results (usually first)
    rule_ids = [p["rule_id"] for p in results]
    assert "FIN-001" in rule_ids, f"FIN-001 not found in {rule_ids}"
    
    # Check that FIN-001 is highly ranked (in top 3)
    assert "FIN-001" in rule_ids[:3], f"FIN-001 not in top 3: {rule_ids[:3]}"
    
    # Verify all passages have required fields
    for passage in results:
        assert "rule_id" in passage
        assert "title" in passage
        assert "text" in passage
        assert "source" in passage
        assert "score" in passage
        assert 0.0 <= passage["score"] <= 1.0


def test_found_rule_ids_filters_made_up_rules():
    """Verify that made-up rule IDs are filtered out."""
    # Simulate search results
    passages = [
        {"rule_id": "FIN-001", "title": "Meals", "text": "...", "source": "Policy", "score": 0.85},
        {"rule_id": "FIN-003", "title": "Deadline", "text": "...", "source": "Policy", "score": 0.78}
    ]
    
    # Reply mentions FIN-001 (real) and FIN-099 (made up)
    reply = "Your meal limit is ₹2,500 per FIN-001. See also FIN-099 for details."
    
    # Only FIN-001 should be returned (FIN-099 is not in passages)
    result = handbook_search.found_rule_ids(reply, passages)
    assert result == ["FIN-001"]
    assert "FIN-099" not in result


def test_found_rule_ids_preserves_order_and_deduplicates():
    """Verify that rule IDs maintain reply order and deduplicate."""
    passages = [
        {"rule_id": "FIN-001", "title": "Meals", "text": "...", "source": "Policy", "score": 0.85},
        {"rule_id": "FIN-003", "title": "Deadline", "text": "...", "source": "Policy", "score": 0.78},
        {"rule_id": "FIN-006", "title": "Transport", "text": "...", "source": "Policy", "score": 0.70}
    ]
    
    # Reply mentions rules in specific order, with FIN-001 repeated
    reply = "Per FIN-003 and FIN-006, then FIN-001, and again FIN-001."
    
    # Should return in order of first mention, deduplicated
    result = handbook_search.found_rule_ids(reply, passages)
    assert result == ["FIN-003", "FIN-006", "FIN-001"]
