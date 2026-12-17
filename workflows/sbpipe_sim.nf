#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Time-Course Simulation Workflow (Nextflow DSL2)
 * Usage: nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml
 */

def isCopasi   = params.simulator == 'Copasi'
def copasiFlag = isCopasi ? '--copasi' : '--no-copasi'
def modelFile  = file("${params.models_dir}/${params.model}")
def modelName  = modelFile.baseName
def modelExt   = ".${modelFile.extension}"
def workOutdir = "${params.outdir}/${modelName}"
def expDsPath  = params.exp_dataset ? file("${params.models_dir}/${params.exp_dataset}").toAbsolutePath().toString() : ''

process SBPIPE_MODEL_CHECKING {
    publishDir "${workOutdir}/sim_checking", mode: 'copy'

    input:
    path model

    output:
    path "${modelName}_check.txt"

    script:
    """
    sbpipe-step model-check \
        --infile "${model}" \
        --outfile "${modelName}_check.txt" \
        --task-name "Time-Course" \
        ${copasiFlag}
    """
}

process SBPIPE_PREPROC {
    publishDir "${workOutdir}/sim_preproc", mode: 'copy'

    input:
    tuple val(rep), path(model), path(check_file)

    output:
    tuple val(rep), path("${modelName}_${rep}${modelExt}")

    script:
    """
    sbpipe-step preproc \
        --infile "${model}" \
        --outfile "${modelName}_${rep}${modelExt}" \
        ${copasiFlag}
    """
}

process SBPIPE_GEN_DATA {
    publishDir "${workOutdir}/sim_preproc", mode: 'copy'

    input:
    tuple val(rep), path(rep_model)

    output:
    tuple val(rep), path("${modelName}_${rep}.csv")

    script:
    """
    sbpipe-step generate-data \
        --infile "${rep_model}" \
        ${copasiFlag}
    """
}

process SBPIPE_SIM_POSTPROC {
    publishDir "${workOutdir}/sim_postproc", mode: 'copy'

    input:
    tuple val(rep), path(raw_csv)

    output:
    path "${modelName}_${rep}.csv"

    script:
    """
    mkdir -p postproc_out
    sbpipe-step sim-postproc \
        --infile "${raw_csv}" \
        --outfile "postproc_out/${modelName}_${rep}.csv" \
        ${copasiFlag}
    mv "postproc_out/${modelName}_${rep}.csv" "${modelName}_${rep}.csv"
    """
}

process SBPIPE_SIM_SUMMARISE_DATA {
    publishDir "${workOutdir}/sim_postproc_by_var", mode: 'copy'

    input:
    tuple val(variable), path(postproc_csvs, stageAs: 'postproc_in/*')

    output:
    tuple val(variable), path("${modelName}_${variable}.csv")

    script:
    """
    sbpipe-step sim-summarise \
        --inputdir postproc_in \
        --model "${modelName}" \
        --outfile "${modelName}_${variable}.csv" \
        --variable "${variable}"
    """
}

process SBPIPE_SIM_GEN_STATS_TABLE {
    publishDir "${workOutdir}/sim_stats", mode: 'copy'

    input:
    tuple val(variable), path(var_csv)

    output:
    path "sim_stats_${modelName}_${variable}.csv"

    script:
    """
    sbpipe-step sim-stats \
        --infile "${var_csv}" \
        --outfile "sim_stats_${modelName}_${variable}.csv" \
        --variable "${variable}"
    """
}

process SBPIPE_SIM_PLOT_SEP {
    publishDir "${workOutdir}/sim_plots", mode: 'copy'

    input:
    tuple val(variable), path(var_csv, stageAs: 'var_in/*')

    output:
    path "*.pdf"

    script:
    def plotExpFlag = params.plot_exp_dataset ? '--plot-exp-dataset' : '--no-plot-exp-dataset'
    """
    sbpipe-step sim-plot-sep \
        --inputdir var_in \
        --outputdir . \
        --model "${modelName}" \
        --exp-dataset "${expDsPath}" \
        ${plotExpFlag} \
        --exp-dataset-alpha ${params.exp_dataset_alpha} \
        --xaxis-label "${params.xaxis_label}" \
        --yaxis-label "${params.yaxis_label}" \
        --variable "${variable}"
    """
}

process SBPIPE_SIM_PLOT_COMB {
    publishDir "${workOutdir}/sim_plots", mode: 'copy'

    input:
    tuple val(variable), path(var_csv, stageAs: 'var_in/*')

    output:
    path "*.pdf"

    script:
    def plotExpFlag = params.plot_exp_dataset ? '--plot-exp-dataset' : '--no-plot-exp-dataset'
    """
    sbpipe-step sim-plot-comb \
        --inputdir var_in \
        --outputdir . \
        --model "${modelName}" \
        --exp-dataset "${expDsPath}" \
        ${plotExpFlag} \
        --exp-dataset-alpha ${params.exp_dataset_alpha} \
        --xaxis-label "${params.xaxis_label}" \
        --yaxis-label "${params.yaxis_label}" \
        --variable "${variable}"
    """
}

process SBPIPE_SIM_LATEX_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path stats_files
    path plot_files, stageAs: 'sim_plots/*'

    output:
    path "report_sim_${modelName}.tex"

    script:
    """
    sbpipe-step report-latex \
        --kind sim \
        --outputdir . \
        --plots-folder sim_plots \
        --model "${modelName}" \
        --prefix "report_sim_"
    """
}

process SBPIPE_PDF_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path tex_file
    path plot_files, stageAs: 'sim_plots/*'

    output:
    path "report_sim_${modelName}.pdf", optional: true

    script:
    """
    sbpipe-step report-pdf \
        --outputdir . \
        --latex-file "${tex_file}"
    """
}

workflow {
    ch_model   = Channel.value(modelFile)
    ch_repeats = Channel.of(1..(params.runs as int))
    ch_vars    = Channel.fromList(params.report_variables as List)

    ch_check    = SBPIPE_MODEL_CHECKING(ch_model)
    ch_preproc  = SBPIPE_PREPROC(ch_repeats.combine(ch_model).combine(ch_check))
    ch_raw      = SBPIPE_GEN_DATA(ch_preproc)
    ch_postproc = SBPIPE_SIM_POSTPROC(ch_raw).collect()

    ch_var_csv  = SBPIPE_SIM_SUMMARISE_DATA(ch_vars.map { v -> tuple(v, null) }.combine(ch_postproc.toList()).map { v, _n, files -> tuple(v, files) })
    ch_stats    = SBPIPE_SIM_GEN_STATS_TABLE(ch_var_csv).collect()
    ch_sep      = SBPIPE_SIM_PLOT_SEP(ch_var_csv)
    ch_comb     = SBPIPE_SIM_PLOT_COMB(ch_var_csv)
    ch_plots    = ch_sep.mix(ch_comb).flatten().collect()

    ch_tex      = SBPIPE_SIM_LATEX_REPORT(ch_stats, ch_plots)
    SBPIPE_PDF_REPORT(ch_tex, ch_plots)
}
