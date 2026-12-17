#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Double Parameter Scan Workflow (Nextflow DSL2)
 * Usage: sbpipe run ps2 -p workflows/params_ps2.yaml
 */

include {
    SBPIPE_MODEL_CHECKING
    SBPIPE_PREPROC
    SBPIPE_GEN_DATA
} from './modules/common'

process SBPIPE_PS2_POSTPROC {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/ps2_postproc" }, mode: 'copy'

    input:
    tuple val(rep), path(raw_csv)
    val model_name
    val copasi_flag

    output:
    tuple val(rep), path("postproc_out/*.csv")

    script:
    """
    mkdir -p postproc_out
    sbpipe-step ps2-postproc \
        --infile "${raw_csv}" \
        --outfile "postproc_out/${model_name}_${rep}.csv" \
        --sim-length ${params.sim_length} \
        ${copasi_flag}
    """
}

process SBPIPE_PS2_PLOT {
    label 'process_high'
    publishDir { "${params.outdir}/${model_name}/ps2_plots" }, mode: 'copy'

    input:
    tuple val(rep), path(tp_csvs, stageAs: 'postproc_in/*')
    val model_name
    val plot_format

    output:
    path "*.${plot_format}"

    script:
    """
    sbpipe-step ps2-plot \
        --model "${model_name}" \
        --scanned-par1 "${params.scanned_par1}" \
        --scanned-par2 "${params.scanned_par2}" \
        --inputdir postproc_in \
        --outputdir . \
        --repeat "${rep}" \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PS2_MARKDOWN_REPORT {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path plot_files, stageAs: 'ps2_plots/*'
    val model_name

    output:
    path "report_ps2_${model_name}.md"

    script:
    """
    sbpipe-step report-markdown \
        --kind ps2 \
        --outputdir . \
        --plots-folder ps2_plots \
        --model "${model_name}" \
        --prefix "report_ps2_" \
        --scanned-par1 "${params.scanned_par1}" \
        --scanned-par2 "${params.scanned_par2}"
    """
}

workflow {
    def isCopasi   = params.simulator == 'Copasi'
    def copasiFlag = isCopasi ? '--copasi' : '--no-copasi'
    def plotFormat = (params.plot_format ?: 'png').toString().toLowerCase()
    def modelFile  = file("${params.models_dir}/${params.model}")
    def modelName  = modelFile.baseName
    def modelExt   = ".${modelFile.extension}"

    ch_model   = Channel.value(modelFile)
    ch_repeats = Channel.of(1..(params.runs as int))

    ch_check    = SBPIPE_MODEL_CHECKING(ch_model, modelName, 'Scan', copasiFlag, 'ps2_checking')
    ch_preproc  = SBPIPE_PREPROC(ch_repeats.combine(ch_model).combine(ch_check), modelName, modelExt, copasiFlag, 'ps2_preproc')
    ch_raw      = SBPIPE_GEN_DATA(ch_preproc, modelName, copasiFlag, 'ps2_preproc')
    ch_postproc = SBPIPE_PS2_POSTPROC(ch_raw, modelName, copasiFlag)
    ch_plots    = SBPIPE_PS2_PLOT(ch_postproc, modelName, plotFormat).flatten().collect()

    SBPIPE_PS2_MARKDOWN_REPORT(ch_plots, modelName)
}
