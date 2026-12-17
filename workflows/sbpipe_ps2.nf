#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Double Parameter Scan Workflow (Nextflow DSL2)
 * Usage: nextflow run workflows/sbpipe_ps2.nf -params-file workflows/params_ps2.yaml
 */

def isCopasi   = params.simulator == 'Copasi'
def copasiFlag = isCopasi ? '--copasi' : '--no-copasi'
def modelFile  = file("${params.models_dir}/${params.model}")
def modelName  = modelFile.baseName
def modelExt   = ".${modelFile.extension}"
def workOutdir = "${params.outdir}/${modelName}"

process SBPIPE_MODEL_CHECKING {
    publishDir "${workOutdir}/ps2_checking", mode: 'copy'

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
    publishDir "${workOutdir}/ps2_preproc", mode: 'copy'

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
    publishDir "${workOutdir}/ps2_preproc", mode: 'copy'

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

process SBPIPE_PS2_POSTPROC {
    publishDir "${workOutdir}/ps2_postproc", mode: 'copy'

    input:
    tuple val(rep), path(raw_csv)

    output:
    tuple val(rep), path("postproc_out/*.csv")

    script:
    """
    mkdir -p postproc_out
    sbpipe-step ps2-postproc \
        --infile "${raw_csv}" \
        --outfile "postproc_out/${modelName}_${rep}.csv" \
        --sim-length ${params.sim_length} \
        ${copasiFlag}
    """
}

process SBPIPE_PS2_PLOT {
    publishDir "${workOutdir}/ps2_plots", mode: 'copy'

    input:
    tuple val(rep), path(tp_csvs, stageAs: 'postproc_in/*')

    output:
    path "*.pdf"

    script:
    """
    sbpipe-step ps2-plot \
        --model "${modelName}" \
        --scanned-par1 "${params.scanned_par1}" \
        --scanned-par2 "${params.scanned_par2}" \
        --inputdir postproc_in \
        --outputdir . \
        --repeat "${rep}"
    """
}

process SBPIPE_PS2_LATEX_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path plot_files, stageAs: 'ps2_plots/*'

    output:
    path "report_ps2_${modelName}.tex"

    script:
    """
    sbpipe-step report-latex \
        --kind ps2 \
        --outputdir . \
        --plots-folder ps2_plots \
        --model "${modelName}" \
        --prefix "report_ps2_" \
        --scanned-par1 "${params.scanned_par1}" \
        --scanned-par2 "${params.scanned_par2}"
    """
}

process SBPIPE_PDF_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path tex_file
    path plot_files, stageAs: 'ps2_plots/*'

    output:
    path "report_ps2_${modelName}.pdf", optional: true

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
    ch_postproc = SBPIPE_PS2_POSTPROC(ch_raw)
    ch_plots    = SBPIPE_PS2_PLOT(ch_postproc).flatten().collect()

    ch_tex      = SBPIPE_PS2_LATEX_REPORT(ch_plots)
    SBPIPE_PDF_REPORT(ch_tex, ch_plots)
}
