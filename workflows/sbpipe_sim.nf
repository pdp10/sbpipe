#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Time-Course Simulation Workflow (Nextflow DSL2)
 * Usage: sbpipe run sim -p workflows/params_sim.yaml
 */

include {
    SBPIPE_MODEL_CHECKING
    SBPIPE_PREPROC
    SBPIPE_GEN_DATA
} from './modules/common'

process SBPIPE_SIM_POSTPROC {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/sim_postproc" }, mode: 'copy'

    input:
    tuple val(rep), path(raw_csv)
    val model_name
    val copasi_flag

    output:
    path "${model_name}_${rep}.csv"

    script:
    """
    mkdir -p postproc_out
    sbpipe-step sim-postproc \
        --infile "${raw_csv}" \
        --outfile "postproc_out/${model_name}_${rep}.csv" \
        ${copasi_flag}
    mv "postproc_out/${model_name}_${rep}.csv" "${model_name}_${rep}.csv"
    """
}

process SBPIPE_SIM_SUMMARISE_DATA {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/sim_postproc_by_var" }, mode: 'copy'

    input:
    val variable
    path postproc_csvs, stageAs: 'postproc_in/*'
    val model_name

    output:
    tuple val(variable), path("${model_name}_${variable}.csv")

    script:
    """
    sbpipe-step sim-summarise \
        --inputdir postproc_in \
        --model "${model_name}" \
        --outfile "${model_name}_${variable}.csv" \
        --variable "${variable}"
    """
}

process SBPIPE_SIM_GEN_STATS_TABLE {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/sim_stats" }, mode: 'copy'

    input:
    tuple val(variable), path(var_csv)
    val model_name

    output:
    path "sim_stats_${model_name}_${variable}.csv"

    script:
    """
    sbpipe-step sim-stats \
        --infile "${var_csv}" \
        --outfile "sim_stats_${model_name}_${variable}.csv" \
        --variable "${variable}"
    """
}

process SBPIPE_SIM_PLOT_SEP {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/sim_plots" }, mode: 'copy'

    input:
    tuple val(variable), path(var_csv, stageAs: 'var_in/*')
    val model_name
    val exp_ds_path
    val plot_format

    output:
    path "*.${plot_format}"

    script:
    def plotExpFlag = params.plot_exp_dataset ? '--plot-exp-dataset' : '--no-plot-exp-dataset'
    """
    sbpipe-step sim-plot-sep \
        --inputdir var_in \
        --outputdir . \
        --model "${model_name}" \
        --exp-dataset "${exp_ds_path}" \
        ${plotExpFlag} \
        --exp-dataset-alpha ${params.exp_dataset_alpha} \
        --xaxis-label "${params.xaxis_label}" \
        --yaxis-label "${params.yaxis_label}" \
        --variable "${variable}" \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_SIM_PLOT_COMB {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/sim_plots" }, mode: 'copy'

    input:
    tuple val(variable), path(var_csv, stageAs: 'var_in/*')
    val model_name
    val exp_ds_path
    val plot_format

    output:
    path "*.${plot_format}"

    script:
    def plotExpFlag = params.plot_exp_dataset ? '--plot-exp-dataset' : '--no-plot-exp-dataset'
    """
    sbpipe-step sim-plot-comb \
        --inputdir var_in \
        --outputdir . \
        --model "${model_name}" \
        --exp-dataset "${exp_ds_path}" \
        ${plotExpFlag} \
        --exp-dataset-alpha ${params.exp_dataset_alpha} \
        --xaxis-label "${params.xaxis_label}" \
        --yaxis-label "${params.yaxis_label}" \
        --variable "${variable}" \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_SIM_MARKDOWN_REPORT {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path stats_files, stageAs: 'sim_stats/*'
    path plot_files, stageAs: 'sim_plots/*'
    val model_name

    output:
    path "report_sim_${model_name}.md"

    script:
    """
    STATS_ARGS=()
    for f in sim_stats/*.csv; do
        [ -e "\$f" ] && STATS_ARGS+=(--stats-file "\$f")
    done
    sbpipe-step report-markdown \
        --kind sim \
        --outputdir . \
        --plots-folder sim_plots \
        --model "${model_name}" \
        --prefix "report_sim_" \
        "\${STATS_ARGS[@]}"
    """
}

workflow {
    def isCopasi   = params.simulator == 'Copasi'
    def copasiFlag = isCopasi ? '--copasi' : '--no-copasi'
    def plotFormat = (params.plot_format ?: 'png').toString().toLowerCase()
    def modelFile  = file("${params.models_dir}/${params.model}")
    def modelName  = modelFile.baseName
    def modelExt   = ".${modelFile.extension}"
    def expDsPath  = params.exp_dataset ? file("${params.models_dir}/${params.exp_dataset}").toAbsolutePath().toString() : ''

    ch_model   = Channel.value(modelFile)
    ch_repeats = Channel.of(1..(params.runs as int))
    ch_vars    = Channel.fromList(params.report_variables as List)

    ch_check    = SBPIPE_MODEL_CHECKING(ch_model, modelName, 'Time-Course', copasiFlag, 'sim_checking')
    ch_preproc  = SBPIPE_PREPROC(ch_repeats.combine(ch_model).combine(ch_check), modelName, modelExt, copasiFlag, 'sim_preproc')
    ch_raw      = SBPIPE_GEN_DATA(ch_preproc, modelName, copasiFlag, 'sim_preproc')
    ch_postproc = SBPIPE_SIM_POSTPROC(ch_raw, modelName, copasiFlag).collect()

    ch_var_csv  = SBPIPE_SIM_SUMMARISE_DATA(ch_vars, ch_postproc, modelName)
    ch_stats    = SBPIPE_SIM_GEN_STATS_TABLE(ch_var_csv, modelName).collect()
    ch_sep      = SBPIPE_SIM_PLOT_SEP(ch_var_csv, modelName, expDsPath, plotFormat)
    ch_comb     = SBPIPE_SIM_PLOT_COMB(ch_var_csv, modelName, expDsPath, plotFormat)
    ch_plots    = ch_sep.mix(ch_comb).flatten().collect()

    SBPIPE_SIM_MARKDOWN_REPORT(ch_stats, ch_plots, modelName)
}
