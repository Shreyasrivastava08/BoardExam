"""Offline unit tests for v2.2.0-rag Bloom, similarity, weightage, rubric, and validator."""

from __future__ import annotations

from rag_backend.api.routes_mock_factory import _attach_realism_metadata
from tools.mock_factory.batch_assembler import assemble_subject_mocks
from tools.mock_factory.bloom_tagger import BLOOM_LEVELS, bloom_distribution, tag_question
from tools.mock_factory.config import load_subject_blueprints
from tools.mock_factory.rubric_builder import build_step_marking
from tools.mock_factory.similarity_checker import find_near_duplicates
from tools.mock_factory.validator import report_bloom_and_similarity, report_true_devanagari_ratio
from tools.mock_factory.weightage import get_high_yield_weights, get_subject_metadata, match_unit_weight


def test_bloom_6_level_tagging_and_distribution() -> None:
    samples = [
        {"id": "1", "question_text": "ओम के नियम की परिभाषा लिखिए।", "marks": 1},
        {"id": "2", "question_text": "पूर्ण आंतरिक परावर्तन की व्याख्या कीजिए।", "marks": 2},
        {"id": "3", "question_text": "दिए गए परिपथ में धारा की गणना कीजिए।", "marks": 3},
        {"id": "4", "question_text": "DNA और RNA के बीच अंतर का विश्लेषण कीजिए।", "marks": 3},
        {"id": "5", "question_text": "तर्क सहित मूल्यांकन कीजिए कि यह कथन उचित है।", "marks": 5},
        {"id": "6", "question_text": "Design a simple circuit diagram to verify the law.", "marks": 5},
    ]
    tags = [tag_question(q) for q in samples]
    assert set(tags) == set(BLOOM_LEVELS)

    balanced = bloom_distribution(samples)
    assert balanced["active_levels"] == 6
    assert balanced["collapsed"] is False
    assert balanced["severity"] == "ok"

    collapsed_qs = [
        {"id": f"r-{i}", "question_text": "परिभाषा लिखिए।", "marks": 1} for i in range(6)
    ]
    collapsed = bloom_distribution(collapsed_qs)
    assert collapsed["active_levels"] == 1
    assert collapsed["collapsed"] is True
    assert collapsed["severity"] == "error"


def test_similarity_checker_flags_near_duplicates_hi_and_en() -> None:
    # Two near-identical Hindi questions + one distinct set -> > 3% duplicate rate
    questions_hi = [
        {"id": "h1", "question_text": "गौस का नियम लिखिए तथा इसके दो अनुप्रयोग समझाइए।"},
        {"id": "h2", "question_text": "गौस का नियम लिखिए तथा इसके प्रमुख दो अनुप्रयोग समझाइए।"},
        {"id": "h3", "question_text": "डी-ब्रॉग्ली तरंगदैर्ध्य का सूत्र व्युत्पन्न कीजिए।"},
        {"id": "h4", "question_text": "मेंडल के पृथक्करण नियम का वर्णन कीजिए।"},
    ]
    res_hi = find_near_duplicates(questions_hi, threshold=0.80, max_rate_pct=3.0)
    assert len(res_hi["duplicate_pairs"]) >= 1
    assert res_hi["duplicate_rate_pct"] > 3.0
    assert res_hi["flagged"] is True

    # Two near-identical English questions
    questions_en = [
        {"id": "e1", "question_text": "Explain the central theme of the chapter Lost Spring in detail."},
        {"id": "e2", "question_text": "Explain the central theme of the chapter Lost Spring in details."},
        {"id": "e3", "question_text": "Write an article on environmental conservation and renewable energy."},
    ]
    res_en = find_near_duplicates(questions_en, threshold=0.85, max_rate_pct=3.0)
    assert len(res_en["duplicate_pairs"]) >= 1
    assert res_en["flagged"] is True

    # Distinct questions stay below 3%
    distinct = [
        {"id": "d1", "question_text": "प्रकाश के व्यतिकरण की शर्तें लिखिए।"},
        {"id": "d2", "question_text": "आवश्यक अमीनो अम्लों के नाम बताइए।"},
        {"id": "d3", "question_text": "समाकलन द्वारा वृत्त का क्षेत्रफल ज्ञात कीजिए।"},
    ]
    res_ok = find_near_duplicates(distinct, threshold=0.85, max_rate_pct=3.0)
    assert res_ok["duplicate_rate_pct"] == 0.0
    assert res_ok["flagged"] is False


def test_weightage_loads_upmsp_blueprint_2026_27() -> None:
    phy_weights = get_high_yield_weights("151-Physics")
    optics = next(w for w in phy_weights if "Optics" in w["unit"])
    assert optics["marks"] == 13 and optics["out_of"] == 70

    math_weights = get_high_yield_weights("131-Math")
    calc = next(w for w in math_weights if "Calculus" in w["unit"])
    assert calc["marks"] == 44 and calc["out_of"] == 100

    bio_weights = get_high_yield_weights("153-Biology")
    genetics = next(w for w in bio_weights if "Genetics" in w["unit"])
    assert genetics["marks"] == 18 and genetics["out_of"] == 70

    chem_weights = get_high_yield_weights("152-Chemistry")
    organic = next(w for w in chem_weights if "Organic" in w["unit"])
    assert organic["marks"] == 24 and organic["out_of"] == 70

    hindi_weights = get_high_yield_weights("101-Hindi")
    sanskrit = next(w for w in hindi_weights if "संस्कृत" in w["unit"])
    assert sanskrit["marks"] == 14 and sanskrit["out_of"] == 100

    assert get_subject_metadata("101-Hindi")["shift_mode"] == "morning"
    assert get_subject_metadata("151-Physics")["shift_mode"] == "afternoon"
    assert get_subject_metadata("151-Physics")["zero_negative_marking"] is True
    assert match_unit_weight("151-Physics", "Optics") > match_unit_weight("151-Physics", "Unknown Unit")


def test_step_marking_sums_strictly_without_fake_templates() -> None:
    q = {
        "marks": 5,
        "solution_steps": [
            "दिए गए मान और सूत्र लिखिए।",
            "समीकरण में मान प्रतिस्थापित कीजिए।",
            "अंतिम उत्तर और मात्रक प्राप्त कीजिए।",
        ],
    }
    rubric = build_step_marking(q)
    assert len(rubric) == 3
    assert sum(step["marks"] for step in rubric) == 5
    assert all(isinstance(step["marks"], int) and step["marks"] > 0 for step in rubric)

    # More steps than marks merges trailing steps cleanly
    q_short = {"marks": 2, "solution_steps": ["पहला चरण।", "दूसरा चरण।", "तीसरा चरण।"]}
    r_short = build_step_marking(q_short)
    assert len(r_short) == 2
    assert sum(step["marks"] for step in r_short) == 2

    # Empty steps never generate fake English templates
    assert build_step_marking({"marks": 3, "solution_steps": []}) == []
    assert build_step_marking({"marks": 0, "solution_steps": ["एक चरण"]}) == []


def test_true_devanagari_ratio_and_wrapper_detection() -> None:
    wrapped = "Identify the concept in unit Optics — सही उत्तर लिखिए।"
    rep = report_true_devanagari_ratio(wrapped)
    assert rep["has_wrapper"] is True
    assert "Identify the concept in unit" in rep["wrapper_phrases_found"]
    assert "— सही उत्तर लिखिए।" in rep["wrapper_phrases_found"]
    assert 0.0 < rep["true_ratio"] < 0.70

    pure_hi = "प्रकाश का परावर्तन और अपवर्तन के नियम लिखिए।"
    rep_hi = report_true_devanagari_ratio(pure_hi)
    assert rep_hi["has_wrapper"] is False
    assert rep_hi["true_ratio"] == 1.0


def test_assembler_and_route_hook_attach_realism_metadata() -> None:
    bps = load_subject_blueprints()
    corpus = [
        {
            "id": f"p-{i}",
            "subject": "151-Physics",
            "unit": "Optics" if i % 2 == 0 else "Modern Physics",
            "question_type": "mcq" if i < 10 else "short_2",
            "marks": 1 if i < 10 else 3,
            "question_text": f"प्रकाशिकी प्रश्न {i} की व्याख्या और गणना कीजिए।",
            "options": ["अ", "ब", "स", "द"] if i < 10 else [],
            "correct_answer": "विकल्प अ",
            "solution_steps": [f"सूत्र लागू करने पर चरण {i}।", f"गणना पूर्ण करने पर उत्तर {i}।"],
        }
        for i in range(25)
    ]
    mocks = assemble_subject_mocks("151-Physics", bps["151-Physics"], corpus, mocks_per_subject=2)
    m0 = mocks[0]
    assert m0["shift_mode"] == "afternoon"
    assert m0["zero_negative_marking"] is True
    assert "marks_policy_hi" in m0

    first_q = m0["sections"][0]["questions"][0]
    assert first_q["bloom_level"] in BLOOM_LEVELS
    assert sum(s["marks"] for s in first_q["step_marking"]) == first_q["marks"]

    report = report_bloom_and_similarity(mocks, threshold=0.85)
    assert "bloom" in report and "similarity" in report
    assert "counts" in report["bloom"]

    paper = _attach_realism_metadata({"mock_id": "test-1", "subject": "101-Hindi"})
    assert paper["shift_mode"] == "morning"
    assert paper["zero_negative_marking"] is True
    assert "marks_policy_hi" in paper
