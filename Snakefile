# Fecundity pipeline: young mass production rate vs. adult body mass.
#
#   raw AnAge, PanTHERIA (downloaded, checksum-verified), FAO DAD-IS
#     -> preprocess + filter (per database; removals logged)
#     -> merge AnAge + PanTHERIA (wild placental mammals)
#     -> derive litters/yr, young/yr, young mass rate
#     -> fit power laws -> plot
#     -> check outputs (pytest)
#
# Run:  snakemake -c1          Unit tests only:  pytest tests -m "not outputs"

configfile: "config.yaml"

PY = "python"
FIGURES = ["calculation", "young_mass_rate", "litter_tradeoff", "young_mass_rate_talk"]


rule all:
    input:
        expand("figures/fecundity_{fig}.png", fig=FIGURES),
        "figures/fecundity_young_mass_rate_talk.pdf",  # vector copy for slides
        "tables/power_law_fits.md",
        "tables/phylo_fits.md",
        "tables/all_fits.csv",
        "tables/livestock_mass_sensitivity.md",
        "results/checks.ok",


rule download:
    # Fetch AnAge / PanTHERIA and verify the pinned checksum (config: downloads).
    output:
        "data/downloads/{path}",
    params:
        db=lambda wc: {v: k for k, v in config["raw"].items()}["data/downloads/" + wc.path],
    shell:
        "{PY} scripts/download.py {params.db} --config config.yaml --out {output}"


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
        upham_taxonomy=config["upham2019"]["taxonomy"],
        code=["scripts/merge.py", "src/lifehist/merge.py"],
    output:
        merged="results/merged/mammals.csv",
        log="results/filter_log/merged_mammals.csv",
    shell:
        "{PY} scripts/merge.py --anage {input.anage} --pantheria {input.pantheria} "
        "--upham-taxonomy {input.upham_taxonomy} --out {output.merged} --log {output.log}"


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


rule phylo_tips:
    input:
        mammals="results/derived/mammals.csv",
        livestock="results/derived/livestock.csv",
        config="config.yaml",
        upham_taxonomy=config["upham2019"]["taxonomy"],
        code=["scripts/phylo.py", "src/lifehist/phylo.py"],
    output:
        taxonomy="results/phylo/tips_taxonomy.csv",
        upham="results/phylo/tips_upham2019.csv",
    shell:
        "{PY} scripts/phylo.py tips --config {input.config} --mammals {input.mammals} "
        "--livestock {input.livestock} --out {output.taxonomy} --upham-out {output.upham}"


PHYLO_TRAITS = "neonate_mass_g,litter_size,litters_per_year,young_per_year,young_mass_rate_g_per_yr"


rule phylo_fit_taxonomy:
    # OLS/PGLS and RMA/phylo. RMA on a tree built from taxonomy. Needs R with
    # ape, phylolm and phytools.
    input:
        tips="results/phylo/tips_taxonomy.csv",
        code="scripts/phylo_fit.R",
    output:
        "results/phylo/fits_taxonomy.csv",
    shell:
        "Rscript scripts/phylo_fit.R {input.tips} {PHYLO_TRAITS} {output}"


rule phylo_fit_upham:
    # Same fits on the Upham et al. 2019 tree.
    input:
        tips="results/phylo/tips_upham2019.csv",
        tree=config["upham2019"]["tree"],
        code="scripts/phylo_fit.R",
    output:
        "results/phylo/fits_upham2019.csv",
    params:
        dom=config["upham2019"]["domestication_myr"],
    shell:
        "Rscript scripts/phylo_fit.R {input.tips} {PHYLO_TRAITS} {output} {input.tree} {params.dom}"


rule phylo_table:
    input:
        fits=["results/phylo/fits_taxonomy.csv", "results/phylo/fits_upham2019.csv"],
        code=["scripts/phylo.py", "src/lifehist/phylo.py"],
    output:
        "tables/phylo_fits.md",
    shell:
        "{PY} scripts/phylo.py table --fits {input.fits} --out {output}"


rule all_fits:
    # Every fit (ODR + bootstrap; OLS, PGLS, RMA, phylo. RMA on both trees) in one CSV.
    input:
        odr="results/fits.csv",
        phylo=["results/phylo/fits_taxonomy.csv", "results/phylo/fits_upham2019.csv"],
        code=["scripts/summary.py", "src/lifehist/summary.py"],
    output:
        "tables/all_fits.csv",
    shell:
        "{PY} scripts/summary.py --odr {input.odr} --phylo {input.phylo} --out {output}"


rule livestock_mass_sensitivity:
    # Livestock vs. wild trends with livestock mass = female vs. mean of sexes.
    input:
        raw=config["raw"]["fao"],
        mammals="results/derived/mammals.csv",
        fits="results/fits.csv",
        all_fits="tables/all_fits.csv",
        config="config.yaml",
        code=["scripts/sensitivity.py", "src/lifehist/sensitivity.py",
              "src/lifehist/preprocess.py", "src/lifehist/derive.py"],
    output:
        csv="results/livestock_mass_sensitivity.csv",
        table="tables/livestock_mass_sensitivity.md",
    shell:
        "{PY} scripts/sensitivity.py --config {input.config} --mammals {input.mammals} "
        "--fits {input.fits} --all-fits {input.all_fits} --out {output.csv} "
        "--table {output.table}"


rule plot:
    input:
        mammals="results/derived/mammals.csv",
        livestock="results/derived/livestock.csv",
        fits="results/fits.csv",
        all_fits="tables/all_fits.csv",
        config="config.yaml",
        code=["scripts/plot.py", "src/lifehist/plot.py"],
    output:
        "figures/fecundity_{fig}.{ext}",
    wildcard_constraints:
        fig="|".join(FIGURES),
        ext="png|pdf",
    shell:
        "{PY} scripts/plot.py {wildcards.fig} --config {input.config} "
        "--mammals {input.mammals} --livestock {input.livestock} "
        "--fits {input.fits} --all-fits {input.all_fits} --out {output}"


rule check_outputs:
    input:
        "results/derived/mammals.csv",
        "results/derived/livestock.csv",
        "results/fits.csv",
        expand("results/filter_log/{db}.csv", db=["anage", "pantheria", "fao", "merged_mammals"]),
        "tables/all_fits.csv",
        tests="tests/test_outputs.py",
    output:
        touch("results/checks.ok"),
    shell:
        "{PY} -m pytest -q {input.tests}"
