import numpy as np
import polars as pl
import pytest

from config import RAW_CSV_PATH
from src.analysis import fit_models, hedges_g, load_data, unique_profiles


@pytest.fixture(scope="module")
def people():
    return load_data(RAW_CSV_PATH)


def test_repeated_profiles_are_found(people):
    profiles = unique_profiles(people)
    attributes = [c for c in people.columns if c not in ("person_id", "profile_id")]
    assert people.height == 374
    assert profiles.height == 132
    assert not profiles.select(attributes).is_duplicated().any()


def test_bmi_labels_are_merged(people):
    assert set(people["bmi_group"]) == {"Normal", "Overweight", "Obese"}


def test_hedges_g_matches_hand_calculation():
    # Means 3 and 2, pooled SD 1, correction 1 - 3 / (4 * 4 - 1) = 0.8
    g, low, high = hedges_g([2, 3, 4], [1, 2, 3])
    assert g == pytest.approx(0.8)
    assert low < g < high


def test_adjustment_removes_a_known_confounder():
    """Age drives both sleep and stress here, and sleep has no effect of its own."""
    rng = np.random.default_rng(0)
    n = 2000
    age = rng.normal(40, 10, n)
    sleep = 7 + 0.05 * (age - 40) + rng.normal(0, 0.5, n)
    stress = 5 - 0.1 * (age - 40) + rng.normal(0, 1, n)
    df = pl.DataFrame(
        {
            "profile_id": np.arange(n),
            "age": age,
            "sleep_duration": sleep,
            "stress_level": stress,
            "heart_rate": rng.normal(70, 5, n),
            "quality_of_sleep": rng.normal(7, 1, n),
            "physical_activity_level": rng.normal(60, 10, n),
            "gender": rng.choice(["Female", "Male"], n),
            "occupation_group": rng.choice(["Nurse", "Doctor"], n),
            "bmi_group": rng.choice(["Normal", "Overweight", "Obese"], n),
        }
    )
    table = fit_models(df)
    stress_rows = table[table["outcome"] == "Stress level"].set_index("model")["estimate"]
    assert stress_rows["Unadjusted"] < -0.5
    assert abs(stress_rows["Adjusted"]) < 0.15
