"""Run the full analysis: python main.py"""

from config import IMAGES_DIR, RAW_CSV_PATH, RESULTS_DIR
from src.analysis import compare_groups, fit_models, load_data, unique_profiles
from src.plots import plot_estimates


def main():
    people = load_data(RAW_CSV_PATH)
    profiles = unique_profiles(people)
    print(f"{people.height} rows, {profiles.height} unique profiles\n")

    tables = {
        "group_comparison": compare_groups(profiles),
        "group_comparison_all_rows": compare_groups(people),
        "adjusted_estimates": fit_models(profiles),
        "adjusted_estimates_all_rows": fit_models(people, cluster=True),
    }
    RESULTS_DIR.mkdir(exist_ok=True)
    for name, table in tables.items():
        table.to_csv(RESULTS_DIR / f"{name}.csv", index=False, float_format="%.6g")
        print(f"{name}\n{table.round(3).to_string(index=False)}\n")

    plot_estimates(tables["adjusted_estimates"], IMAGES_DIR / "adjusted_estimates.png")


if __name__ == "__main__":
    main()
