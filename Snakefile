rule preprocess:
    input:
        "data/raw/metadata.csv",
        "src/preprocess.py"
    output:
        "data/processed/processed_metadata.csv"
    shell:
        "python src/preprocess.py"


rule analyze_rest:
    input:
        "data/processed/processed_metadata.csv",
        "src/analyze_rest.py"
    output:
        "data/processed/rest_analysis.csv"
    shell:
        "cd src && python analyze_rest.py"


rule statistics:
    input:
        "data/processed/rest_analysis.csv",
        "src/statistics.py"
    output:
        "results/figures/all_capacity_changes_histogram.png",
        "results/figures/positive_capacity_changes_histogram.png",
        "results/figures/rest_times_histogram.png",
        "results/figures/rest_vs_capacity.png",
        "results/figures/regeneration_rate.png",
        "results/figures/rest_comparison.png",
        "results/figures/battery_regeneration_rate.png"
    shell:
        "cd src && python statistics.py"


rule prediction:
    input:
        "data/processed/rest_analysis.csv",
        "src/prediction.py"
    shell:
        "cd src && python prediction.py"


rule tests:
    input:
        "data/processed/processed_metadata.csv",
        "data/processed/rest_analysis.csv"
    shell:
        "python -m pytest tests/ -v"
