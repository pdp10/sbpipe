# API Reference

## Top-Level Package & CLI

::: sbpipe
    options:
      members:
        - sbpipe_version
        - sbpipe_license
        - sbpipe_logo
        - create_project_structure
        - sbpipe

## Analysis Modules

### Time-Course Simulation (`sbpipe.analysis.sim`)

::: sbpipe.analysis.sim
    options:
      members:
        - summarise_data
        - gen_stats_table
        - plot_comb_sims
        - plot_sep_sims
        - sbpiper_sim

### Single-Parameter Scan (`sbpipe.analysis.ps1`)

::: sbpipe.analysis.ps1
    options:
      members:
        - plot_single_param_scan_data
        - plot_single_param_scan_data_homogen
        - sbpiper_ps1

### Double-Parameter Scan (`sbpipe.analysis.ps2`)

::: sbpipe.analysis.ps2
    options:
      members:
        - plot_double_param_scan_data
        - sbpiper_ps2

### Parameter Estimation (`sbpipe.analysis.pe`)

::: sbpipe.analysis.pe
    options:
      members:
        - pe_ds_preproc
        - sampled_ple_analysis
        - parameter_density_analysis
        - sampled_2d_ple_analysis
        - objval_vs_iters_analysis
        - parameter_pca_analysis
        - sbpiper_pe

## Markdown Reporting (`sbpipe.report.markdown_reports`)

::: sbpipe.report.markdown_reports
    options:
      members:
        - csv_to_markdown_table
        - markdown_report_sim
        - markdown_report_ps1
        - markdown_report_ps2
        - markdown_report_pe

## Workflow Discovery & Validation (`sbpipe.workflows`)

::: sbpipe.workflows
    options:
      members:
        - get_workflows_dir
        - get_schema_path
        - validate_params_file
        - build_nextflow_command
        - launch_workflow

## Native SBML Bridge (`sbpipe.simul.sbml`)

::: sbpipe.simul.sbml
    options:
      members:
        - has_basico
        - run_sbml_timecourse
