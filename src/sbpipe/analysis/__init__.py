# This file is part of sbpipe.
#
# sbpipe is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# sbpipe is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with sbpipe.  If not, see <http://www.gnu.org/licenses/>.

"""Statistical analysis and visualization routines (Python port of sbpiper)."""

from sbpipe.analysis.pe import (
    OBJVAL_COL,
    combine_param_best_fits_stats,
    combine_param_ple_stats,
    compute_aic,
    compute_aicc,
    compute_bic,
    compute_cl_objval,
    compute_fratio_threshold,
    compute_sampled_ple_stats,
    get_param_names,
    left_ci,
    leftCI,
    objval_vs_iters_analysis,
    parameter_density_analysis,
    parameter_pca_analysis,
    pe_ds_preproc,
    plot_objval_vs_iters,
    plot_parameter_density,
    plot_sampled_2d_ple,
    plot_sampled_ple,
    replace_colnames,
    right_ci,
    rightCI,
    sampled_2d_ple_analysis,
    sampled_ple_analysis,
    sbpiper_pe,
)
from sbpipe.analysis.plots import (
    histogramplot,
    normalise_vec,
    plot_combined_tc,
    plot_fits,
    plot_heatmap_tc,
    plot_raw_dataset,
    plot_repeated_tc,
    scatterplot,
    scatterplot_log10,
    scatterplot_ple,
    scatterplot_w_colour,
)
from sbpipe.analysis.ps1 import (
    get_sorted_level_indexes,
    plot_single_param_scan_data,
    plot_single_param_scan_data_homogen,
    sbpiper_ps1,
)
from sbpipe.analysis.ps2 import plot_double_param_scan_data, sbpiper_ps2
from sbpipe.analysis.sim import (
    check_exp_dataset,
    gen_stats_table,
    kurtosis,
    load_exp_dataset,
    plot_comb_sims,
    plot_sep_sims,
    sbpiper_sim,
    skewness,
    summarise_data,
)
from sbpipe.analysis.themes import (
    SUPPORTED_PLOT_FORMATS,
    apply_theme,
    basic_theme,
    color_ramp_palette,
    matlab_like_cmap,
    pca_theme,
    tc_theme,
    validate_plot_format,
)

__all__ = [
    "OBJVAL_COL",
    "SUPPORTED_PLOT_FORMATS",
    "apply_theme",
    "basic_theme",
    "check_exp_dataset",
    "color_ramp_palette",
    "combine_param_best_fits_stats",
    "combine_param_ple_stats",
    "compute_aic",
    "compute_aicc",
    "compute_bic",
    "compute_cl_objval",
    "compute_fratio_threshold",
    "compute_sampled_ple_stats",
    "gen_stats_table",
    "get_param_names",
    "get_sorted_level_indexes",
    "histogramplot",
    "kurtosis",
    "leftCI",
    "left_ci",
    "load_exp_dataset",
    "matlab_like_cmap",
    "normalise_vec",
    "objval_vs_iters_analysis",
    "parameter_density_analysis",
    "parameter_pca_analysis",
    "pca_theme",
    "pe_ds_preproc",
    "plot_comb_sims",
    "plot_combined_tc",
    "plot_double_param_scan_data",
    "plot_fits",
    "plot_heatmap_tc",
    "plot_objval_vs_iters",
    "plot_parameter_density",
    "plot_raw_dataset",
    "plot_repeated_tc",
    "plot_sampled_2d_ple",
    "plot_sampled_ple",
    "plot_sep_sims",
    "plot_single_param_scan_data",
    "plot_single_param_scan_data_homogen",
    "replace_colnames",
    "rightCI",
    "right_ci",
    "sampled_2d_ple_analysis",
    "sampled_ple_analysis",
    "sbpiper_pe",
    "sbpiper_ps1",
    "sbpiper_ps2",
    "sbpiper_sim",
    "scatterplot",
    "scatterplot_log10",
    "scatterplot_ple",
    "scatterplot_w_colour",
    "skewness",
    "summarise_data",
    "tc_theme",
    "validate_plot_format",
]
