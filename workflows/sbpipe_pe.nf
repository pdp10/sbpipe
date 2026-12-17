#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

/*
 * SBpipe Parameter Estimation Workflow (Nextflow DSL2)
 * Usage: nextflow run workflows/sbpipe_pe.nf -params-file workflows/params_pe.yaml
 */

def isCopasi     = params.simulator == 'Copasi'
def copasiFlag   = isCopasi ? '--copasi' : '--no-copasi'
def logFlag      = params.logspace ? '--logspace' : '--no-logspace'
def sciFlag      = params.scientific_notation ? '--scientific-notation' : '--no-scientific-notation'
def modelFile    = file("${params.models_dir}/${params.model}")
def modelName    = modelFile.baseName
def modelExt     = ".${modelFile.extension}"
def workOutdir   = "${params.outdir}/${modelName}"
def variables    = (params.report_variables as List)
def paramFlags   = variables.collect { "--param \"${it}\"" }.join(' ')
def expDatasets  = (params.exp_dataset instanceof List ? params.exp_dataset : (params.exp_dataset ? [params.exp_dataset] : []))
def expFiles     = expDatasets.collect { file("${params.models_dir}/${it}") }

def pairs2d = []
for (int i = 0; i < variables.size(); i++) {
    for (int j = i + 1; j < variables.size(); j++) {
        pairs2d << [variables[i], variables[j]]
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

process SBPIPE_MODEL_CHECKING {
    publishDir "${workOutdir}/pe_checking", mode: 'copy'

    input:
    path model

    output:
    path "${modelName}_check.txt"

    script:
    """
    sbpipe-step model-check \
        --infile "${model}" \
        --outfile "${modelName}_check.txt" \
        --task-name "Parameter Estimation" \
        ${copasiFlag}
    """
}

process SBPIPE_PREPROC {
    publishDir "${workOutdir}/pe_preproc", mode: 'copy'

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
    publishDir "${workOutdir}/pe_preproc", mode: 'copy'

    input:
    tuple val(rep), path(rep_model)
    path exp_datasets

    output:
    tuple val(rep), path("${modelName}_${rep}.csv")

    script:
    """
    sbpipe-step generate-data \
        --infile "${rep_model}" \
        ${copasiFlag}
    """
}

process SBPIPE_PE_POSTPROC {
    publishDir "${workOutdir}/pe_postproc", mode: 'copy'

    input:
    tuple val(rep), path(raw_csv)

    output:
    path "${modelName}_${rep}.csv"

    script:
    """
    mkdir -p postproc_out
    sbpipe-step pe-postproc \
        --infile "${raw_csv}" \
        --outfile "postproc_out/${modelName}_${rep}.csv" \
        ${copasiFlag}
    mv "postproc_out/${modelName}_${rep}.csv" "${modelName}_${rep}.csv"
    """
}

process SBPIPE_PE_COLLECT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path postproc_csvs, stageAs: 'postproc_in/*'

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
        ${copasiFlag}
    """
}

process SBPIPE_PE_PREPROC_BEST {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path best_fits

    output:
    path "${params.logspace ? 'final_estim_collection_log10.csv' : 'final_estim_collection.csv'}"

    script:
    """
    cp "${best_fits}" work_best.csv
    sbpipe-step pe-preproc \
        --filename work_best.csv \
        ${paramFlags} \
        ${logFlag} \
        --best-fits
    if [ "${params.logspace}" = "true" ]; then
        mv work_best_log10.csv final_estim_collection_log10.csv
    else
        mv work_best.csv final_estim_collection.csv
    fi
    """
}

process SBPIPE_PE_PREPROC_ALL {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path all_fits

    output:
    path "${params.logspace ? 'all_estim_collection_log10.csv' : 'all_estim_collection.csv'}", emit: fits
    path "param_estim_summary.csv", emit: summary

    script:
    """
    cp "${all_fits}" work_all.csv
    sbpipe-step pe-preproc \
        --filename work_all.csv \
        ${paramFlags} \
        ${logFlag} \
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
    publishDir "${workOutdir}/pe_plots", mode: 'copy'

    input:
    tuple val(variable), path(all_fits), path(summary)

    output:
    path "${modelName}_approx_ple_${variable}.pdf", emit: plot
    path "${modelName}_approx_ple_${variable}.csv", emit: stats

    script:
    """
    sbpipe-step pe-ple \
        --model "${modelName}" \
        --filename "${all_fits}" \
        --parameter "${variable}" \
        --plots-dir . \
        --summary-file "${summary}" \
        ${logFlag} \
        ${sciFlag}
    """
}

process SBPIPE_PE_COMBINE_PLE_STATS {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path ple_csvs, stageAs: 'ple_in/*'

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
    publishDir "${workOutdir}/pe_plots", mode: 'copy'

    input:
    tuple val(variable), path(best_fits)

    output:
    path "${modelName}_best_fits_${variable}.pdf", emit: plot
    path "${modelName}_best_fits_${variable}.csv", emit: stats

    script:
    """
    sbpipe-step pe-density \
        --model "${modelName}" \
        --filename "${best_fits}" \
        --parameter "${variable}" \
        --plots-dir . \
        --thres BestFits \
        --best-fits-percent ${params.best_fits_percent} \
        ${logFlag} \
        ${sciFlag}
    """
}

process SBPIPE_PE_COMBINE_BEST_FITS_STATS {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path best_csvs, stageAs: 'best_in/*'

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
    publishDir "${workOutdir}/pe_plots", mode: 'copy'

    input:
    tuple val(thres), val(variable), path(all_fits), path(summary)

    output:
    path "*.pdf", optional: true

    script:
    """
    sbpipe-step pe-density \
        --model "${modelName}" \
        --filename "${all_fits}" \
        --parameter "${variable}" \
        --plots-dir . \
        --thres "${thres}" \
        --best-fits-percent ${params.best_fits_percent} \
        --summary-file "${summary}" \
        ${logFlag} \
        ${sciFlag}
    """
}

process SBPIPE_PE_PCA {
    publishDir "${workOutdir}/pe_plots", mode: 'copy'

    input:
    path best_fits

    output:
    path "*.pdf", optional: true
    path "*_PCA_*.csv", optional: true

    script:
    """
    sbpipe-step pe-pca \
        --model "${modelName}" \
        --filename "${best_fits}" \
        --plots-dir . \
        --best-fits-percent ${params.best_fits_percent}
    """
}

process SBPIPE_PE_2D_PLE_BEST {
    publishDir "${workOutdir}/pe_plots", mode: 'copy'

    input:
    tuple val(var1), val(var2), path(best_fits)

    output:
    path "${modelName}_ple_2d_best_fits_${var1}_${var2}.pdf"

    script:
    """
    sbpipe-step pe-2d-ple \
        --model "${modelName}" \
        --filename "${best_fits}" \
        --parameter1 "${var1}" \
        --parameter2 "${var2}" \
        --plots-dir . \
        --thres BestFits \
        --best-fits-percent ${params.best_fits_percent} \
        ${logFlag} \
        ${sciFlag}
    """
}

process SBPIPE_PE_2D_PLE_CL {
    publishDir "${workOutdir}/pe_plots", mode: 'copy'

    input:
    tuple val(thres), val(var1), val(var2), path(all_fits), path(summary)

    output:
    path "*.pdf", optional: true

    script:
    """
    sbpipe-step pe-2d-ple \
        --model "${modelName}" \
        --filename "${all_fits}" \
        --parameter1 "${var1}" \
        --parameter2 "${var2}" \
        --plots-dir . \
        --thres "${thres}" \
        --best-fits-percent ${params.best_fits_percent} \
        --summary-file "${summary}" \
        ${logFlag} \
        ${sciFlag}
    """
}

process SBPIPE_PE_OBJVAL_VS_ITERS {
    publishDir "${workOutdir}/pe_plots", mode: 'copy'

    input:
    path all_fits

    output:
    path "${modelName}_objval_vs_iter.pdf"

    script:
    """
    sbpipe-step pe-objval \
        --model "${modelName}" \
        --filename "${all_fits}" \
        --plots-dir .
    """
}

process SBPIPE_PE_LATEX_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path summary
    path ple_details
    path best_details
    path plot_files, stageAs: 'pe_plots/*'

    output:
    path "report_pe_${modelName}.tex"

    script:
    """
    sbpipe-step report-latex \
        --kind pe \
        --outputdir . \
        --plots-folder pe_plots \
        --model "${modelName}" \
        --prefix "report_pe_"
    """
}

process SBPIPE_PDF_REPORT {
    publishDir "${workOutdir}", mode: 'copy'

    input:
    path tex_file
    path plot_files, stageAs: 'pe_plots/*'

    output:
    path "report_pe_${modelName}.pdf", optional: true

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
    ch_vars    = Channel.fromList(variables)
    ch_pairs   = Channel.fromList(pairs2d)
    ch_dens_cl = Channel.fromList(densityThresholds)
    ch_2d_cl   = Channel.fromList(ple2dThresholds)

    ch_check    = SBPIPE_MODEL_CHECKING(ch_model)
    ch_preproc  = SBPIPE_PREPROC(ch_repeats.combine(ch_model).combine(ch_check))
    ch_raw      = SBPIPE_GEN_DATA(ch_preproc, expFiles)
    ch_postproc = SBPIPE_PE_POSTPROC(ch_raw).collect()

    collected   = SBPIPE_PE_COLLECT(ch_postproc)
    ch_best     = SBPIPE_PE_PREPROC_BEST(collected.best_fits)
    preproc_all = SBPIPE_PE_PREPROC_ALL(collected.all_fits)

    ple_res     = SBPIPE_PE_SAMPLED_PLE(ch_vars.combine(preproc_all.fits).combine(preproc_all.summary))
    ch_ple_det  = SBPIPE_PE_COMBINE_PLE_STATS(ple_res.stats.collect())

    dens_best   = SBPIPE_PE_DENSITY_BEST(ch_vars.combine(ch_best))
    ch_best_det = SBPIPE_PE_COMBINE_BEST_FITS_STATS(dens_best.stats.collect())

    ch_dens_p   = SBPIPE_PE_DENSITY_CL(ch_dens_cl.combine(ch_vars).combine(preproc_all.fits).combine(preproc_all.summary))
    pca_res     = SBPIPE_PE_PCA(ch_best)
    ch_2d_best  = SBPIPE_PE_2D_PLE_BEST(ch_pairs.combine(ch_best))
    ch_2d_cl_p  = SBPIPE_PE_2D_PLE_CL(ch_2d_cl.combine(ch_pairs).combine(preproc_all.fits).combine(preproc_all.summary))
    ch_objval   = SBPIPE_PE_OBJVAL_VS_ITERS(preproc_all.fits)

    ch_plots    = ple_res.plot
        .mix(dens_best.plot, ch_dens_p, pca_res[0], ch_2d_best, ch_2d_cl_p, ch_objval)
        .flatten()
        .collect()

    ch_tex      = SBPIPE_PE_LATEX_REPORT(preproc_all.summary, ch_ple_det, ch_best_det, ch_plots)
    SBPIPE_PDF_REPORT(ch_tex, ch_plots)
}
