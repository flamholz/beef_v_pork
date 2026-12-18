# Fecundity pipeline: young mass production rate vs. adult body mass.
#
#   raw AnAge, PanTHERIA, FAO DAD-IS
#     -> preprocess + filter (per database; removals logged)
#     -> merge AnAge + PanTHERIA (wild placental mammals)
#     -> derive litters/yr, young/yr, young mass rate
#     -> fit power laws -> plot
#     -> check outputs (pytest)
#
# Run:  snakemake -c1          Unit tests only:  pytest tests -m "not outputs"

configfile: "config.yaml"

PY = "python"
FIGURES = ["calculation", "young_mass_rate", "litter_tradeoff"]


rule all:
    input:
        expand("figures/fecundity_{fig}.png", fig=FIGURES),
        "tables/power_law_fits.md",
        "tables/phylo_fits.md",
        "results/checks.ok",


rule preprocess:
    input:
        raw=lambda wc: config["raw"][wc.db],
        config="config.yaml",
        code=["scripts/preprocess.py", "src/lifehist/preprocess.py", "src/lifehist/filters.py"],
    output:
        clean="results/clean/{db}.csv",
        log="results/filter_log/{db}.csv",
    wildcard_constraints:
        db="anage|pantheria|fao",
    shell:
        "{PY} scripts/preprocess.py {wildcards.db} --config {input.config} "
        "--out {output.clean} --log {output.log}"


rule merge_mammals:
    input:
        anage="results/clean/anage.csv",
        pantheria="results/clean/pantheria.csv",
        code=["scripts/merge.py", "src/lifehist/merge.py"],
    output:
        merged="results/merged/mammals.csv",
        log="results/filter_log/merged_mammals.csv",
    shell:
        "{PY} scripts/merge.py --anage {input.anage} --pantheria {input.pantheria} "
        "--out {output.merged} --log {output.log}"


def derive_input(wc):
    return {"mammals": "results/merged/mammals.csv",
            "livestock": "results/clean/fao.csv"}[wc.table]


rule derive:
    input:
        data=derive_input,
        config="config.yaml",
        code=["scripts/derive.py", "src/lifehist/derive.py"],
    output:
        "results/derived/{table}.csv",
    wildcard_constraints:
        table="mammals|livestock",
    shell:
        "{PY} scripts/derive.py --config {input.config} --in {input.data} --out {output}"


rule fit:
    input:
        mammals="results/derived/mammals.csv",
        livestock="results/derived/livestock.csv",
        config="config.yaml",
        code=["scripts/fit.py", "src/lifehist/fit.py"],
    output:
        fits="results/fits.csv",
        table="tables/power_law_fits.md",
    shell:
        "{PY} scripts/fit.py --config {input.config} --mammals {input.mammals} "
        "--livestock {input.livestock} --out {output.fits} --table {output.table}"


rule phylo_fit:
    # Fits with and without a taxonomy-based tree (OLS/PGLS, RMA/phylo. RMA). Needs R
    # with ape, phylolm and phytools.
    input:
        mammals="results/derived/mammals.csv",
        livestock="results/derived/livestock.csv",
        config="config.yaml",
        code=["scripts/phylo.py", "scripts/phylo_fit.R", "src/lifehist/phylo.py"],
    output:
        tips="results/phylo/tips.csv",
        fits="results/phylo/fits.csv",
        table="tables/phylo_fits.md",
    params:
        traits="neonate_mass_g,litter_size,litters_per_year,young_per_year,young_mass_rate_g_per_yr",
    shell:
        "{PY} scripts/phylo.py tips --config {input.config} --mammals {input.mammals} "
        "--livestock {input.livestock} --out {output.tips} && "
        "Rscript scripts/phylo_fit.R {output.tips} {params.traits} {output.fits} && "
        "{PY} scripts/phylo.py table --fits {output.fits} --out {output.table}"


rule plot:
    input:
        mammals="results/derived/mammals.csv",
        livestock="results/derived/livestock.csv",
        fits="results/fits.csv",
        config="config.yaml",
        code=["scripts/plot.py", "src/lifehist/plot.py"],
    output:
        "figures/fecundity_{fig}.png",
    wildcard_constraints:
        fig="|".join(FIGURES),
    shell:
        "{PY} scripts/plot.py {wildcards.fig} --config {input.config} "
        "--mammals {input.mammals} --livestock {input.livestock} "
        "--fits {input.fits} --out {output}"


rule check_outputs:
    input:
        "results/derived/mammals.csv",
        "results/derived/livestock.csv",
        "results/fits.csv",
        expand("results/filter_log/{db}.csv", db=["anage", "pantheria", "fao", "merged_mammals"]),
        tests="tests/test_outputs.py",
    output:
        touch("results/checks.ok"),
    shell:
        "{PY} -m pytest -q {input.tests}"
