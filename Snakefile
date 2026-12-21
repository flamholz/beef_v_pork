# Fecundity pipeline: young mass production rate vs. adult body mass.
#
#   raw Ernest 2003, AnAge, PanTHERIA (downloaded, checksum-verified), FAO DAD-IS
#     -> preprocess + filter (per database; removals logged)
#     -> wild placental mammals (config wild.source): Ernest 2003 alone
#        (default; female masses) or AnAge + PanTHERIA merged
#     -> derive litters/yr, young/yr, young mass rate
#     -> fit power laws -> plot
#     -> check outputs (pytest)
#
# Run:  snakemake -c1          Unit tests only:  pytest tests -m "not outputs"

configfile: "config.yaml"

PY = "python"
WILD = config["wild"]["source"]
WILD_DBS = {"ernest": ["ernest"], "anage_pantheria": ["anage", "pantheria"]}[WILD]
FIGURES = ["calculation", "young_mass_rate", "litter_tradeoff", "young_mass_rate_talk",
           "young_mass_rate_per_mass_talk", "genus_deviation_talk", "genus_litter_size_talk",
           "genus_litter_deviation_talk"]


rule all:
    input:
        expand("figures/fecundity_{fig}.png", fig=FIGURES),
        "figures/fecundity_young_mass_rate_talk.pdf",  # vector copies for slides
        "figures/fecundity_young_mass_rate_per_mass_talk.pdf",
        "figures/fecundity_genus_deviation_talk.pdf",
        "figures/fecundity_genus_litter_size_talk.pdf",
        "figures/fecundity_genus_litter_deviation_talk.pdf",
        "tables/power_law_fits.md",
        "tables/phylo_fits.md",
        "tables/all_fits.csv",
        "tables/livestock_mass_sensitivity.md",
        "tables/livestock_breeds_vs_wild_trend.csv",
        "results/checks.ok",


rule download:
    # Fetch Ernest / AnAge / PanTHERIA / GLEAM and verify the pinned checksum (config: downloads).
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
        db="ernest|anage|pantheria|fao",
    shell:
        "{PY} scripts/preprocess.py {wildcards.db} --config {input.config} "
        "--out {output.clean} --log {output.log}"


rule merge_mammals:
    # AnAge + PanTHERIA (used when wild.source: anage_pantheria).
    input:
        anage="results/clean/anage.csv",
        pantheria="results/clean/pantheria.csv",
        upham_taxonomy=config["upham2019"]["taxonomy"],
        code=["scripts/merge.py", "src/lifehist/merge.py"],
    output:
        merged="results/merged/anage_pantheria.csv",
        log="results/filter_log/merged_mammals.csv",
    shell:
        "{PY} scripts/merge.py --anage {input.anage} --pantheria {input.pantheria} "
        "--upham-taxonomy {input.upham_taxonomy} --out {output.merged} --log {output.log}"


rule ernest_mammals:
    # Ernest 2003 alone (wild.source: ernest), names standardized to Upham et al.
    input:
        ernest="results/clean/ernest.csv",
        upham_taxonomy=config["upham2019"]["taxonomy"],
        code=["scripts/merge.py", "src/lifehist/merge.py"],
    output:
        merged="results/merged/ernest.csv",
        log="results/filter_log/ernest_mammals.csv",
    shell:
        "{PY} scripts/merge.py --single ernest={input.ernest} "
        "--upham-taxonomy {input.upham_taxonomy} --out {output.merged} --log {output.log}"


def derive_input(wc):
    return {"mammals": f"results/merged/{WILD}.csv",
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
        "results/phylo/tips_upham2019.csv",
    shell:
        "{PY} scripts/phylo.py tips --config {input.config} --mammals {input.mammals} "
        "--livestock {input.livestock} --out {output}"


PHYLO_TRAITS = "neonate_mass_g,litter_size,litters_per_year,young_per_year,young_mass_rate_g_per_yr"


rule phylo_fit_upham:
    # OLS/PGLS and RMA/phylo. RMA on the Upham et al. 2019 tree. Needs R with
    # ape, phylolm and phytools.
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


rule phylo_boot_upham:
    # Bootstrap of the wild-only phylo. RMA fit of young mass rate (config: phylo_bootstrap).
    input:
        tips="results/phylo/tips_upham2019.csv",
        tree=config["upham2019"]["tree"],
        code="scripts/phylo_boot.R",
    output:
        "results/phylo/boot_upham2019.csv",
    params:
        n=config["phylo_bootstrap"]["n_draws"],
        seed=config["phylo_bootstrap"]["seed"],
        dup=config["phylo_bootstrap"]["duplicate_myr"],
    threads: 4
    shell:
        "Rscript scripts/phylo_boot.R {input.tips} young_mass_rate_g_per_yr {output} "
        "{input.tree} {params.n} {params.seed} {params.dup} {threads}"


rule phylo_table:
    input:
        fits="results/phylo/fits_upham2019.csv",
        code=["scripts/phylo.py", "src/lifehist/phylo.py"],
    output:
        "tables/phylo_fits.md",
    shell:
        "{PY} scripts/phylo.py table --fits {input.fits} --out {output}"


rule all_fits:
    # Every fit (ODR + bootstrap; OLS, PGLS, RMA, phylo. RMA on the Upham tree) in one CSV.
    input:
        odr="results/fits.csv",
        phylo="results/phylo/fits_upham2019.csv",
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


rule livestock_export:
    # Filtered livestock breeds, grouped by taxonomy, ranked by young mass rate
    # relative to the wild-mammal trend (phylo. RMA; ODR ratio also given).
    input:
        livestock="results/derived/livestock.csv",
        fits="results/fits.csv",
        all_fits="tables/all_fits.csv",
        config="config.yaml",
        code=["scripts/livestock_export.py", "src/lifehist/livestock_export.py",
              "src/lifehist/sensitivity.py"],
    output:
        "tables/livestock_breeds_vs_wild_trend.csv",
    shell:
        "{PY} scripts/livestock_export.py --config {input.config} "
        "--livestock {input.livestock} --fits {input.fits} "
        "--all-fits {input.all_fits} --out {output}"


rule gleam:
    # FAO GLEAM 2.0 regional cattle and pig defaults, drawn on the calculation
    # figure as an independent reference for the DAD-IS breeds (not fitted).
    input:
        raw=config["raw"]["gleam"],
        config="config.yaml",
        code=["scripts/gleam.py", "src/lifehist/gleam.py"],
    output:
        "results/gleam.csv",
    shell:
        "{PY} scripts/gleam.py --config {input.config} --out {output}"


rule vetted:
    # Vetted commercial beef cattle and pig records (USDA MARC; Danish and
    # Irish recorded herds), drawn on the calculation figure (not fitted).
    input:
        records=config["raw"]["vetted"],
        sources=config["raw"]["vetted_sources"],
        config="config.yaml",
        code=["scripts/vetted.py", "src/lifehist/vetted.py"],
    output:
        "results/vetted_livestock.csv",
    shell:
        "{PY} scripts/vetted.py --config {input.config} --out {output}"


rule plot:
    input:
        mammals="results/derived/mammals.csv",
        livestock="results/derived/livestock.csv",
        fits="results/fits.csv",
        all_fits="tables/all_fits.csv",
        gleam="results/gleam.csv",
        vetted="results/vetted_livestock.csv",
        phylo_boot="results/phylo/boot_upham2019.csv",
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
        "--fits {input.fits} --all-fits {input.all_fits} --gleam {input.gleam} "
        "--vetted {input.vetted} --phylo-boot {input.phylo_boot} --out {output}"


rule check_outputs:
    input:
        "results/derived/mammals.csv",
        "results/derived/livestock.csv",
        "results/fits.csv",
        expand("results/filter_log/{db}.csv",
               db=WILD_DBS + ["fao", {"ernest": "ernest_mammals",
                                      "anage_pantheria": "merged_mammals"}[WILD]]),
        "tables/all_fits.csv",
        "tables/livestock_breeds_vs_wild_trend.csv",
        "results/gleam.csv",
        "results/vetted_livestock.csv",
        tests="tests/test_outputs.py",
    output:
        touch("results/checks.ok"),
    shell:
        "{PY} -m pytest -q {input.tests}"
