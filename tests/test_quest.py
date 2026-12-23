"""Tests for the offline quest generator."""

import pytest

from quest_generator import SUPPORTED_THEMES, generate_quest


def test_forest_level_three_contains_required_defeat_phrase():
    quest = generate_quest("forest", 3)
    assert "defeat the bandits" in quest


def test_forest_level_three_contains_required_level_phrase():
    quest = generate_quest("forest", 3)
    assert "level 3 challenges" in quest


@pytest.mark.parametrize("theme", SUPPORTED_THEMES)
def test_all_supported_themes_generate_quests(theme):
    quest = generate_quest(theme, 2)
    assert isinstance(quest, str)
    assert "Objective:" in quest
    assert "Challenge:" in quest
    assert "Reward:" in quest


def test_generated_quest_contains_story_matter():
    quest = generate_quest("forest", 4)
    assert len(quest) > 450
    assert "Objective:" in quest
    assert "Challenge:" in quest
    assert "Reward:" in quest


def test_heist_quest_is_relevant():
    quest = generate_quest("heist", 2)
    assert "vault" in quest.lower() or "steal" in quest.lower()


def test_dragon_quest_is_relevant():
    quest = generate_quest("dragon", 4)
    assert "dragon" in quest.lower() or "wyrm" in quest.lower()


@pytest.mark.parametrize("difficulty", [1, 5])
def test_valid_boundary_difficulties_are_supported(difficulty):
    quest = generate_quest("dungeon", difficulty)
    assert f"level {difficulty} challenges" in quest


@pytest.mark.parametrize("theme", ["", "space", "forest "])
def test_invalid_themes_are_rejected(theme):
    with pytest.raises(ValueError):
        generate_quest(theme, 2)


@pytest.mark.parametrize("difficulty", [0, 6, -1])
def test_out_of_range_difficulty_is_rejected(difficulty):
    with pytest.raises(ValueError):
        generate_quest("forest", difficulty)
