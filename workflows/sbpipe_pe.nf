#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Parameter Estimation Workflow (Nextflow DSL2)
 * Usage: sbpipe run pe -p workflows/params_pe.yaml
 */

include {
    SBPIPE_MODEL_CHECKING
    SBPIPE_PREPROC
    SBPIPE_GEN_DATA_WITH_DATASETS
} from './modules/common'

process SBPIPE_PE_POSTPROC {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/pe_postproc" }, mode: 'copy'

    input:
    tuple val(rep), path(raw_csv)
    val model_name
    val copasi_flag

    output:
    path "${model_name}_${rep}.csv"

    script:
    """
    mkdir -p postproc_out
    sbpipe-step pe-postproc \
        --infile "${raw_csv}" \
        --outfile "postproc_out/${model_name}_${rep}.csv" \
        ${copasi_flag}
    mv "postproc_out/${model_name}_${rep}.csv" "${model_name}_${rep}.csv"
    """
}

process SBPIPE_PE_COLLECT {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path postproc_csvs, stageAs: 'postproc_in/*'
    val model_name
    val copasi_flag

    output:
    path "final_estim_collection.csv", emit: best_fits
    path "all_estim_collection.csv",   emit: all_fits

    script:
    """
    sbpipe-step pe-collect \
        --inputdir postproc_in \
        --outputdir . \
        --best-fits-file final_estim_collection.csv \
        --all-fits-file all_estim_collection.csv \
        ${copasi_flag}
    """
}

process SBPIPE_PE_PREPROC_BEST {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path best_fits
    val model_name
    val param_flags
    val log_flag

    output:
    path "${params.logspace ? 'final_estim_collection_log10.csv' : 'final_estim_collection.csv'}"

    script:
    """
    cp "${best_fits}" work_best.csv
    sbpipe-step pe-preproc \
        --filename work_best.csv \
        ${param_flags} \
        ${log_flag} \
        --best-fits
    if [ "${params.logspace}" = "true" ]; then
        mv work_best_log10.csv final_estim_collection_log10.csv
    else
        mv work_best.csv final_estim_collection.csv
    fi
    """
}

process SBPIPE_PE_PREPROC_ALL {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path all_fits
    val model_name
    val param_flags
    val log_flag

    output:
    path "${params.logspace ? 'all_estim_collection_log10.csv' : 'all_estim_collection.csv'}", emit: fits
    path "param_estim_summary.csv", emit: summary

    script:
    """
    cp "${all_fits}" work_all.csv
    sbpipe-step pe-preproc \
        --filename work_all.csv \
        ${param_flags} \
        ${log_flag} \
        --all-fits \
        --data-point-num ${params.data_point_num} \
        --summary-file param_estim_summary.csv
    if [ "${params.logspace}" = "true" ]; then
        mv work_all_log10.csv all_estim_collection_log10.csv
    else
        mv work_all.csv all_estim_collection.csv
    fi
    """
}

process SBPIPE_PE_SAMPLED_PLE {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/pe_plots" }, mode: 'copy'

    input:
    tuple val(variable), path(all_fits), path(summary)
    val model_name
    val log_flag
    val sci_flag
    val plot_format

    output:
    path "${model_name}_approx_ple_${variable}.${plot_format}", emit: plot
    path "${model_name}_approx_ple_${variable}.csv", emit: stats

    script:
    """
    sbpipe-step pe-ple \
        --model "${model_name}" \
        --filename "${all_fits}" \
        --parameter "${variable}" \
        --plots-dir . \
        --summary-file "${summary}" \
        ${log_flag} \
        ${sci_flag} \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PE_COMBINE_PLE_STATS {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path ple_csvs, stageAs: 'ple_in/*'
    val model_name

    output:
    path "param_estim_details.csv"

    script:
    """
    sbpipe-step pe-ple-combine \
        --plots-dir ple_in \
        --outfile param_estim_details.csv
    """
}

process SBPIPE_PE_DENSITY_BEST {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/pe_plots" }, mode: 'copy'

    input:
    tuple val(variable), path(best_fits)
    val model_name
    val log_flag
    val sci_flag
    val plot_format

    output:
    path "${model_name}_best_fits_${variable}.${plot_format}", emit: plot
    path "${model_name}_best_fits_${variable}.csv", emit: stats

    script:
    """
    sbpipe-step pe-density \
        --model "${model_name}" \
        --filename "${best_fits}" \
        --parameter "${variable}" \
        --plots-dir . \
        --thres BestFits \
        --best-fits-percent ${params.best_fits_percent} \
        ${log_flag} \
        ${sci_flag} \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PE_COMBINE_BEST_FITS_STATS {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path best_csvs, stageAs: 'best_in/*'
    val model_name

    output:
    path "param_estim_best_fits_details.csv"

    script:
    """
    sbpipe-step pe-best-fits-combine \
        --plots-dir best_in \
        --outfile param_estim_best_fits_details.csv
    """
}

process SBPIPE_PE_DENSITY_CL {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/pe_plots" }, mode: 'copy'

    input:
    tuple val(thres), val(variable), path(all_fits), path(summary)
    val model_name
    val log_flag
    val sci_flag
    val plot_format

    output:
    path "*.${plot_format}", optional: true

    script:
    """
    sbpipe-step pe-density \
        --model "${model_name}" \
        --filename "${all_fits}" \
        --parameter "${variable}" \
        --plots-dir . \
        --thres "${thres}" \
        --best-fits-percent ${params.best_fits_percent} \
        --summary-file "${summary}" \
        ${log_flag} \
        ${sci_flag} \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PE_PCA {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/pe_plots" }, mode: 'copy'

    input:
    path best_fits
    val model_name
    val plot_format

    output:
    path "*.${plot_format}", optional: true
    path "*_PCA_*.csv", optional: true

    script:
    """
    sbpipe-step pe-pca \
        --model "${model_name}" \
        --filename "${best_fits}" \
        --plots-dir . \
        --best-fits-percent ${params.best_fits_percent} \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PE_2D_PLE_BEST {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/pe_plots" }, mode: 'copy'

    input:
    tuple val(var1), val(var2), path(best_fits)
    val model_name
    val log_flag
    val sci_flag
    val plot_format

    output:
    path "${model_name}_ple_2d_best_fits_${var1}_${var2}.${plot_format}"

    script:
    """
    sbpipe-step pe-2d-ple \
        --model "${model_name}" \
        --filename "${best_fits}" \
        --parameter1 "${var1}" \
        --parameter2 "${var2}" \
        --plots-dir . \
        --thres BestFits \
        --best-fits-percent ${params.best_fits_percent} \
        ${log_flag} \
        ${sci_flag} \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PE_2D_PLE_CL {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/pe_plots" }, mode: 'copy'

    input:
    tuple val(thres), val(var1), val(var2), path(all_fits), path(summary)
    val model_name
    val log_flag
    val sci_flag
    val plot_format

    output:
    path "*.${plot_format}", optional: true

    script:
    """
    sbpipe-step pe-2d-ple \
        --model "${model_name}" \
        --filename "${all_fits}" \
        --parameter1 "${var1}" \
        --parameter2 "${var2}" \
        --plots-dir . \
        --thres "${thres}" \
        --best-fits-percent ${params.best_fits_percent} \
        --summary-file "${summary}" \
        ${log_flag} \
        ${sci_flag} \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PE_OBJVAL_VS_ITERS {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/pe_plots" }, mode: 'copy'

    input:
    path all_fits
    val model_name
    val plot_format

    output:
    path "${model_name}_objval_vs_iter.${plot_format}"

    script:
    """
    sbpipe-step pe-objval \
        --model "${model_name}" \
        --filename "${all_fits}" \
        --plots-dir . \
        --plot-format "${plot_format}"
    """
}

process SBPIPE_PE_MARKDOWN_REPORT {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}" }, mode: 'copy'

    input:
    path summary
    path ple_details
    path best_details
    path plot_files, stageAs: 'pe_plots/*'
    val model_name

    output:
    path "report_pe_${model_name}.md"

    script:
    """
    sbpipe-step report-markdown \
        --kind pe \
        --outputdir . \
        --plots-folder pe_plots \
        --model "${model_name}" \
        --prefix "report_pe_" \
        --stats-file "${summary}" \
        --stats-file "${ple_details}" \
        --stats-file "${best_details}"
    """
}

workflow {
    def isCopasi    = params.simulator == 'Copasi'
    def copasiFlag  = isCopasi ? '--copasi' : '--no-copasi'
    def logFlag     = params.logspace ? '--logspace' : '--no-logspace'
    def sciFlag     = params.scientific_notation ? '--scientific-notation' : '--no-scientific-notation'
    def plotFormat  = (params.plot_format ?: 'png').toString().toLowerCase()
    def modelFile   = file("${params.models_dir}/${params.model}")
    def modelName   = modelFile.baseName
    def modelExt    = ".${modelFile.extension}"
    def variables   = (params.report_variables as List)
    def paramFlags  = variables.collect { v -> "--param \"${v}\"" }.join(' ')
    def expDatasets = (params.exp_dataset instanceof List ? params.exp_dataset : (params.exp_dataset ? [params.exp_dataset] : []))
    def expFiles    = expDatasets.collect { ds -> file("${params.models_dir}/${ds}") }

    def pairs2d = []
    if (variables.size() > 1) {
        (0..<variables.size()).each { i ->
            ((i + 1)..<variables.size()).each { j ->
                pairs2d << [variables[i], variables[j]]
            }
        }
    }

    def densityThresholds = ['CL66', 'CL95', 'CL99']
    if (params.plot_2d_all_corr) {
        densityThresholds << 'All'
    }

    def ple2dThresholds = []
    if (params.plot_2d_66cl_corr) { ple2dThresholds << 'CL66' }
    if (params.plot_2d_95cl_corr) { ple2dThresholds << 'CL95' }
    if (params.plot_2d_99cl_corr) { ple2dThresholds << 'CL99' }
    if (params.plot_2d_all_corr)  { ple2dThresholds << 'All'  }

    ch_model   = Channel.value(modelFile)
    ch_repeats = Channel.of(1..(params.runs as int))
    ch_vars    = Channel.fromList(variables)
    ch_pairs   = Channel.fromList(pairs2d)
    ch_dens_cl = Channel.fromList(densityThresholds)
    ch_2d_cl   = Channel.fromList(ple2dThresholds)

    ch_check    = SBPIPE_MODEL_CHECKING(ch_model, modelName, 'Parameter Estimation', copasiFlag, 'pe_checking')
    ch_preproc  = SBPIPE_PREPROC(ch_repeats.combine(ch_model).combine(ch_check), modelName, modelExt, copasiFlag, 'pe_preproc')
    ch_raw      = SBPIPE_GEN_DATA_WITH_DATASETS(ch_preproc, expFiles, modelName, copasiFlag, 'pe_preproc')
    ch_postproc = SBPIPE_PE_POSTPROC(ch_raw, modelName, copasiFlag).collect()

    collected   = SBPIPE_PE_COLLECT(ch_postproc, modelName, copasiFlag)
    ch_best     = SBPIPE_PE_PREPROC_BEST(collected.best_fits, modelName, paramFlags, logFlag)
    preproc_all = SBPIPE_PE_PREPROC_ALL(collected.all_fits, modelName, paramFlags, logFlag)

    ple_res     = SBPIPE_PE_SAMPLED_PLE(ch_vars.combine(preproc_all.fits).combine(preproc_all.summary), modelName, logFlag, sciFlag, plotFormat)
    ch_ple_det  = SBPIPE_PE_COMBINE_PLE_STATS(ple_res.stats.collect(), modelName)

    dens_best   = SBPIPE_PE_DENSITY_BEST(ch_vars.combine(ch_best), modelName, logFlag, sciFlag, plotFormat)
    ch_best_det = SBPIPE_PE_COMBINE_BEST_FITS_STATS(dens_best.stats.collect(), modelName)

    ch_dens_p   = SBPIPE_PE_DENSITY_CL(ch_dens_cl.combine(ch_vars).combine(preproc_all.fits).combine(preproc_all.summary), modelName, logFlag, sciFlag, plotFormat)
    pca_res     = SBPIPE_PE_PCA(ch_best, modelName, plotFormat)
    ch_2d_best  = SBPIPE_PE_2D_PLE_BEST(ch_pairs.combine(ch_best), modelName, logFlag, sciFlag, plotFormat)
    ch_2d_cl_p  = SBPIPE_PE_2D_PLE_CL(ch_2d_cl.combine(ch_pairs).combine(preproc_all.fits).combine(preproc_all.summary), modelName, logFlag, sciFlag, plotFormat)
    ch_objval   = SBPIPE_PE_OBJVAL_VS_ITERS(preproc_all.fits, modelName, plotFormat)

    ch_plots    = ple_res.plot
        .mix(dens_best.plot, ch_dens_p, pca_res[0], ch_2d_best, ch_2d_cl_p, ch_objval)
        .flatten()
        .collect()

    SBPIPE_PE_MARKDOWN_REPORT(preproc_all.summary, ch_ple_det, ch_best_det, ch_plots, modelName)
}
