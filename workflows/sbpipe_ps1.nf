#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Single Parameter Scan Workflow (Nextflow DSL2)
 * Usage: nextflow run workflows/sbpipe_ps1.nf -params-file workflows/params_ps1.yaml
 */

include {
    SBPIPE_MODEL_CHECKING
    SBPIPE_PREPROC
    SBPIPE_GEN_DATA
} from './modules/common'

def isCopasi   = params.simulator == 'Copasi'
def copasiFlag = isCopasi ? '--copasi' : '--no-copasi'
def plotFormat = (params.plot_format ?: 'png').toString().toLowerCase()
def modelFile  = file("${params.models_dir}/${params.model}")
def modelName  = modelFile.baseName
def modelExt   = ".${modelFile.extension}"
def workOutdir = "${params.outdir}/${modelName}"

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
    path "*.${plotFormat}"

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
        --yaxis-label "${params.yaxis_label}" \
        --plot-format "${plotFormat}"
    """
}

process SBPIPE_PS1_MARKDOWN_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path plot_files, stageAs: 'ps1_plots/*'

    output:
    path "report_ps1_${modelName}.md"

    script:
    """
    sbpipe-step report-markdown \
        --kind ps1 \
        --outputdir . \
        --plots-folder ps1_plots \
        --model "${modelName}" \
        --prefix "report_ps1_" \
        --scanned-par "${params.scanned_par}"
    """
}

workflow {
    ch_model   = Channel.value(modelFile)
    ch_repeats = Channel.of(1..(params.runs as int))

    ch_check    = SBPIPE_MODEL_CHECKING(ch_model, modelName, 'Scan', copasiFlag, 'ps1_checking')
    ch_preproc  = SBPIPE_PREPROC(ch_repeats.combine(ch_model).combine(ch_check), modelName, modelExt, copasiFlag, 'ps1_preproc')
    ch_raw      = SBPIPE_GEN_DATA(ch_preproc, modelName, copasiFlag, 'ps1_preproc')
    ch_postproc = SBPIPE_PS1_POSTPROC(ch_raw)
    ch_plots    = SBPIPE_PS1_PLOT(ch_postproc).flatten().collect()

    SBPIPE_PS1_MARKDOWN_REPORT(ch_plots)
}
