"""NeuroTarget v0.1 — pytest test suite."""
import sys
import json
import pytest
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from tools.recommend import recommend, load_kb
from tools.warn import warn
from tools.analyze import analyze, analyze_css, match_to_effect
from tools.compare import compare, score_for_effect
from tools.rewrite_css import rewrite_css
from tools.fix import fix, _tokenize_value, _is_duration, _is_timing


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def demo_spinner(tmp_path):
    css = tmp_path / "spinner.css"
    css.write_text(
        ".spinner { animation-duration: 0.3s; animation-timing-function: ease-in; }\n"
        "@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }"
    )
    return str(css)


@pytest.fixture
def demo_slow_spinner(tmp_path):
    css = tmp_path / "slow.css"
    css.write_text(".slow { animation-duration: 1.5s; animation-timing-function: linear; }")
    return str(css)


# ── recommend ─────────────────────────────────────────────────────────────────

class TestRecommend:
    def test_known_effect_returns_dict(self):
        result = recommend("calm_focus")
        assert isinstance(result, dict)
        assert result["effect"] == "calm_focus"

    def test_primary_regions_non_empty(self):
        result = recommend("calm_focus")
        assert len(result["primary_regions"]) > 0

    def test_all_regions_have_weight(self):
        result = recommend("warm_trust")
        for r in result["primary_regions"]:
            assert 0.0 <= r["weight"] <= 1.0

    def test_stimulus_dimensions_present(self):
        result = recommend("visual_delight")
        assert "stimulus_dimensions" in result
        assert len(result["stimulus_dimensions"]) > 0

    def test_ethical_flag_set_for_dark_pattern(self):
        result = recommend("compulsion_loop")
        assert result["ethical_flag"] is True
        assert result["warning"] is not None

    def test_clean_effect_no_flag(self):
        result = recommend("calm_focus")
        assert result["ethical_flag"] is False

    def test_unknown_effect_raises(self):
        with pytest.raises(ValueError, match="Unknown effect"):
            recommend("nonexistent_effect_xyz")

    def test_citations_present(self):
        result = recommend("calm_focus")
        assert len(result["citations"]) > 0

    def test_all_effects_loadable(self):
        effects_by_id, _, _ = load_kb()
        for eid in effects_by_id:
            result = recommend(eid)
            assert result["effect"] == eid


# ── warn ──────────────────────────────────────────────────────────────────────

class TestWarn:
    def test_dark_pattern_flagged(self):
        result = warn("compulsion_loop")
        assert result["ethical_flag"] is True

    def test_pro_social_alternative_present(self):
        result = warn("urgency_pressure")
        assert result["pro_social_alternative"] is not None

    def test_clean_effect_not_flagged(self):
        result = warn("calm_focus")
        assert result["ethical_flag"] is False

    def test_affected_regions_present(self):
        result = warn("compulsion_loop")
        assert len(result["affected_regions"]) > 0

    def test_unknown_raises(self):
        with pytest.raises(ValueError):
            warn("made_up_dark_pattern")


# ── analyze (CSS heuristic) ───────────────────────────────────────────────────

class TestAnalyzeCSS:
    def test_fast_animation_activates_mt(self):
        css = ".el { animation-duration: 0.1s; }"
        acts = analyze_css(css)
        assert acts.get("MT", 0) > 0.5

    def test_slow_animation_low_mt(self):
        css = ".el { animation-duration: 2.0s; }"
        acts = analyze_css(css)
        assert acts.get("MT", 0) < 0.5

    def test_linear_easing_adds_ppa(self):
        css = ".el { animation-timing-function: linear; }"
        acts = analyze_css(css)
        assert acts.get("PPA", 0) > 0.0

    def test_high_saturation_color_activates_v4(self):
        css = ".el { background: #ff0080; }"  # vivid pink, high saturation
        acts = analyze_css(css)
        assert acts.get("V4", 0) > 0.3

    def test_rotate_transform_adds_mt(self):
        css = "@keyframes { 0% { transform: rotate(0deg); } }"
        acts = analyze_css(css)
        assert acts.get("MT", 0) > 0.0

    def test_full_analyze_css_file(self, demo_spinner):
        result = analyze(demo_spinner)
        assert "predicted_activations" in result
        assert result["source"] == "css_heuristic"

    def test_dominant_effect_is_string(self, demo_spinner):
        result = analyze(demo_spinner)
        assert isinstance(result["dominant_effect"], str)

    def test_nonexistent_file_raises(self):
        with pytest.raises(FileNotFoundError):
            analyze("/does/not/exist.css")

    def test_unsupported_extension_raises(self):
        import tempfile, os
        fd, path = tempfile.mkstemp(suffix=".docx")
        os.close(fd)
        try:
            with pytest.raises(ValueError, match="Unsupported file type"):
                analyze(path)
        finally:
            os.unlink(path)


# ── compare ───────────────────────────────────────────────────────────────────

class TestCompare:
    def test_compare_css_files(self, demo_spinner, demo_slow_spinner):
        result = compare(demo_spinner, demo_slow_spinner, "calm_focus")
        assert "winner" in result
        assert result["winner"] in [Path(demo_spinner).name, Path(demo_slow_spinner).name]

    def test_slow_beats_fast_for_calm_focus(self, demo_spinner, demo_slow_spinner):
        result = compare(demo_spinner, demo_slow_spinner, "calm_focus")
        assert result["winner"] == Path(demo_slow_spinner).name

    def test_margin_is_non_negative(self, demo_spinner, demo_slow_spinner):
        result = compare(demo_spinner, demo_slow_spinner)
        assert result["margin"] >= 0.0

    def test_scores_dict_has_both_files(self, demo_spinner, demo_slow_spinner):
        result = compare(demo_spinner, demo_slow_spinner, "smooth_flow")
        assert len(result["scores"]) == 2


# ── rewrite_css ───────────────────────────────────────────────────────────────

class TestRewriteCSS:
    def test_rewrites_animation_duration(self, demo_spinner):
        result = rewrite_css(demo_spinner, "calm_focus")
        assert "patched_css" in result
        assert "1.2s" in result["patched_css"]

    def test_rewrites_timing_function(self, demo_spinner):
        result = rewrite_css(demo_spinner, "calm_focus")
        assert "linear" in result["patched_css"]

    def test_changes_list_non_empty(self, demo_spinner):
        result = rewrite_css(demo_spinner, "energized_action")
        assert len(result["changes"]) > 0

    def test_header_contains_effect(self, demo_spinner):
        result = rewrite_css(demo_spinner, "playful_joy")
        assert "playful_joy" in result["patched_css"]

    def test_nonexistent_file_raises(self):
        with pytest.raises(FileNotFoundError):
            rewrite_css("/nonexistent.css", "calm_focus")

    def test_unknown_effect_raises(self):
        with pytest.raises(ValueError):
            rewrite_css(__file__, "invalid_effect_xyz")


# ── fix ───────────────────────────────────────────────────────────────────────

class TestFix:
    def test_returns_dict_with_target(self, demo_spinner):
        result = fix(demo_spinner, "calm_focus")
        assert isinstance(result, dict)
        assert result["target_effect"] == "calm_focus"
        assert result["auto_selected_target"] is False

    def test_generates_patches(self, demo_spinner):
        result = fix(demo_spinner, "calm_focus")
        assert result["patch_count"] > 0

    def test_auto_selects_when_no_target(self, demo_spinner):
        result = fix(demo_spinner, None)
        assert result["auto_selected_target"] is True
        assert isinstance(result["target_effect"], str)

    def test_shorthand_preserves_keyframe_name(self, tmp_path):
        css = tmp_path / "shorthand.css"
        css.write_text(".x { animation: tutorialShake 0.5s ease-in-out infinite; }")
        result = fix(str(css), "calm_focus")
        assert "tutorialShake" in result["patched_css"], "Keyframe name lost in shorthand patch"
        assert "infinite" in result["patched_css"], "Iteration count lost in shorthand patch"

    def test_shorthand_preserves_delay(self, tmp_path):
        css = tmp_path / "delay.css"
        css.write_text(".x { animation: pulse 0.3s ease-in 1s 2; }")
        result = fix(str(css), "calm_focus")
        assert "pulse" in result["patched_css"]
        assert "1s" in result["patched_css"], "Delay token lost"

    def test_skips_multi_value_shorthand(self, tmp_path):
        css = tmp_path / "multi.css"
        original = ".x { transition: opacity 0.2s, transform 0.3s ease; }"
        css.write_text(original)
        result = fix(str(css), "calm_focus")
        assert original in result["patched_css"], "Multi-value shorthand should be left alone"

    def test_diff_non_empty_when_changes(self, demo_spinner):
        result = fix(demo_spinner, "calm_focus")
        assert len(result["diff"]) > 0

    def test_idempotent_on_aligned_css(self, tmp_path):
        css = tmp_path / "aligned.css"
        css.write_text(".x { animation-duration: 1.2s; animation-timing-function: linear; }")
        result = fix(str(css), "calm_focus")
        assert result["patch_count"] == 0

    def test_unknown_effect_raises(self, demo_spinner):
        with pytest.raises(ValueError):
            fix(demo_spinner, "invalid_xyz_effect")

    def test_missing_file_raises(self):
        with pytest.raises(FileNotFoundError):
            fix("/does/not/exist.css", "calm_focus")

    def test_non_css_raises(self, tmp_path):
        f = tmp_path / "x.txt"
        f.write_text("not css")
        with pytest.raises(ValueError):
            fix(str(f), "calm_focus")

    def test_no_dark_pattern_in_supported_targets(self, demo_spinner):
        from tools.warn import DARK_PATTERN_IDS
        for dp in DARK_PATTERN_IDS:
            assert dp not in __import__("tools.fix", fromlist=["EFFECT_CSS_PARAMS"]).EFFECT_CSS_PARAMS, (
                f"Dark pattern '{dp}' should not be a valid fix target"
            )

    def test_tokenizer_keeps_parens_intact(self):
        toks = _tokenize_value("0.5s cubic-bezier(0.4, 0, 0.2, 1) infinite")
        assert "cubic-bezier(0.4,0,0.2,1)" in [t.replace(" ", "") for t in toks]

    def test_duration_detector(self):
        assert _is_duration("0.5s")
        assert _is_duration("250ms")
        assert not _is_duration("infinite")
        assert not _is_duration("ease-in")

    def test_timing_detector(self):
        assert _is_timing("linear")
        assert _is_timing("cubic-bezier(0.4,0,0.2,1)")
        assert not _is_timing("0.5s")
        assert not _is_timing("infinite")
