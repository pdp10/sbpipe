/*
 * Shared Nextflow DSL2 processes for SBpipe workflows.
 */

process SBPIPE_MODEL_CHECKING {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/${publish_subdir}" }, mode: 'copy'

    input:
    path model
    val model_name
    val task_name
    val copasi_flag
    val publish_subdir

    output:
    path "${model_name}_check.txt"

    script:
    """
    sbpipe-step model-check \
        --infile "${model}" \
        --outfile "${model_name}_check.txt" \
        --task-name "${task_name}" \
        ${copasi_flag}
    """
}

process SBPIPE_PREPROC {
    label 'process_single'
    publishDir { "${params.outdir}/${model_name}/${publish_subdir}" }, mode: 'copy'

    input:
    tuple val(rep), path(model), path(check_file)
    val model_name
    val model_ext
    val copasi_flag
    val publish_subdir

    output:
    tuple val(rep), path("${model_name}_${rep}${model_ext}")

    script:
    """
    sbpipe-step preproc \
        --infile "${model}" \
        --outfile "${model_name}_${rep}${model_ext}" \
        ${copasi_flag}
    """
}

process SBPIPE_GEN_DATA {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/${publish_subdir}" }, mode: 'copy'

    input:
    tuple val(rep), path(rep_model)
    val model_name
    val copasi_flag
    val publish_subdir

    output:
    tuple val(rep), path("${model_name}_${rep}.csv")

    script:
    def sbmlFlag = params.simulator == 'SBML' ? "--sbml --sbml-duration ${params.sbml_duration} --sbml-intervals ${params.sbml_intervals} --sbml-method ${params.sbml_method}" : '--no-sbml'
    """
    sbpipe-step generate-data \
        --infile "${rep_model}" \
        ${copasi_flag} \
        ${sbmlFlag}
    """
}

process SBPIPE_GEN_DATA_WITH_DATASETS {
    label 'process_medium'
    publishDir { "${params.outdir}/${model_name}/${publish_subdir}" }, mode: 'copy'

    input:
    tuple val(rep), path(rep_model)
    path exp_datasets
    val model_name
    val copasi_flag
    val publish_subdir

    output:
    tuple val(rep), path("${model_name}_${rep}.csv")

    script:
    """
    sbpipe-step generate-data \
        --infile "${rep_model}" \
        ${copasi_flag}
    """
}
