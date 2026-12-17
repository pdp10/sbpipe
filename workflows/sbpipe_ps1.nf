#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Single Parameter Scan Workflow (Nextflow DSL2)
 * Usage: nextflow run workflows/sbpipe_ps1.nf -params-file workflows/params_ps1.yaml
 */

def isCopasi   = params.simulator == 'Copasi'
def copasiFlag = isCopasi ? '--copasi' : '--no-copasi'
def modelFile  = file("${params.models_dir}/${params.model}")
def modelName  = modelFile.baseName
def modelExt   = ".${modelFile.extension}"
def workOutdir = "${params.outdir}/${modelName}"

process SBPIPE_MODEL_CHECKING {
    publishDir "${workOutdir}/ps1_checking", mode: 'copy'

    input:
    path model

    output:
    path "${modelName}_check.txt"

    script:
    """
    sbpipe-step model-check \
        --infile "${model}" \
        --outfile "${modelName}_check.txt" \
        --task-name "Scan" \
        ${copasiFlag}
    """
}

process SBPIPE_PREPROC {
    publishDir "${workOutdir}/ps1_preproc", mode: 'copy'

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
    publishDir "${workOutdir}/ps1_preproc", mode: 'copy'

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

process SBPIPE_PS1_POSTPROC {
    publishDir "${workOutdir}/ps1_postproc", mode: 'copy'

    input:
    tuple val(rep), path(raw_csv)

    output:
    tuple val(rep), path("postproc_out/*.csv")

    script:
    """
    mkdir -p postproc_out
    sbpipe-step ps1-postproc \
        --infile "${raw_csv}" \
        --outfile "postproc_out/${modelName}_${rep}.csv" \
        --scanned-par "${params.scanned_par}" \
        --sim-intervals ${params.simulate__intervals} \
        --ps1-intervals ${params.levels_number} \
        ${copasiFlag}
    """
}

process SBPIPE_PS1_PLOT {
    publishDir "${workOutdir}/ps1_plots", mode: 'copy'

    input:
    tuple val(rep), path(level_csvs, stageAs: 'postproc_in/*')

    output:
    path "*.pdf"

    script:
    def inhibFlag = params.ps1_knock_down_only ? '--inhibition-only' : '--no-inhibition-only'
    def pctFlag   = params.ps1_percent_levels  ? '--percent-levels'  : '--no-percent-levels'
    def homogFlag = params.homogeneous_lines   ? '--homogeneous-lines' : '--no-homogeneous-lines'
    """
    sbpipe-step ps1-plot \
        --model "${modelName}" \
        --inputdir postproc_in \
        --outputdir . \
        --repeat "${rep}" \
        ${inhibFlag} \
        ${pctFlag} \
        --min-level ${params.min_level} \
        --max-level ${params.max_level} \
        --levels-number ${params.levels_number} \
        ${homogFlag} \
        --xaxis-label "${params.xaxis_label}" \
        --yaxis-label "${params.yaxis_label}"
    """
}

process SBPIPE_PS1_LATEX_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path plot_files, stageAs: 'ps1_plots/*'

    output:
    path "report_ps1_${modelName}.tex"

    script:
    """
    sbpipe-step report-latex \
        --kind ps1 \
        --outputdir . \
        --plots-folder ps1_plots \
        --model "${modelName}" \
        --prefix "report_ps1_" \
        --scanned-par "${params.scanned_par}"
    """
}

process SBPIPE_PDF_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path tex_file
    path plot_files, stageAs: 'ps1_plots/*'

    output:
    path "report_ps1_${modelName}.pdf", optional: true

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

    ch_check    = SBPIPE_MODEL_CHECKING(ch_model)
    ch_preproc  = SBPIPE_PREPROC(ch_repeats.combine(ch_model).combine(ch_check))
    ch_raw      = SBPIPE_GEN_DATA(ch_preproc)
    ch_postproc = SBPIPE_PS1_POSTPROC(ch_raw)
    ch_plots    = SBPIPE_PS1_PLOT(ch_postproc).flatten().collect()

    ch_tex      = SBPIPE_PS1_LATEX_REPORT(ch_plots)
    SBPIPE_PDF_REPORT(ch_tex, ch_plots)
}
