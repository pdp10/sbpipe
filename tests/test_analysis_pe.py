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

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from sbpipe.analysis import pe


def test_information_criteria_and_fratio_thresholds() -> None:
    assert pe.compute_aic(10.0, 3) == 16.0
    assert pe.compute_aicc(10.0, 3, 33) == pytest.approx(16.0 + 24.0 / 29.0)
    assert math.isinf(pe.compute_aicc(10.0, 3, 4))
    assert pe.compute_bic(10.0, 3, 33) == pytest.approx(10.0 + 3 * math.log(33))
    assert math.isnan(pe.compute_bic(10.0, 3, 0))

    thresh = pe.compute_fratio_threshold(params=3, data_points=33, level=0.05)
    assert thresh > 1.0
    assert pe.compute_cl_objval(2.0, params=3, data_points=33, level=0.05) == pytest.approx(2.0 * thresh)

    # Unsuccessful path: fewer data points than parameters returns 0 with warning
    with pytest.warns(UserWarning, match="Skipping thresholds"):
        assert pe.compute_fratio_threshold(params=5, data_points=5, level=0.05) == 0.0


def test_replace_colnames_and_get_param_names(tmp_path: Path) -> None:
    cols = [
        "Estimation",
        "ObjectiveValue",
        "Values.k1..InitialValue",
        "Compartments.Cell..InitialVolume",
        "X.Species._0",
    ]
    assert pe.replace_colnames(cols) == ["Estimation", "ObjVal", "k1", "Cell", "Species"]

    f = tmp_path / "best.csv"
    f.write_text("Estimation\tObjectiveValue\tk1\tk2\n1\t0.5\t0.1\t0.2\n", encoding="utf-8")
    assert pe.get_param_names(f) == ["k1", "k2"]


def test_left_right_ci_and_ple_stats() -> None:
    df = pd.DataFrame(
        {
            "ObjVal": [10.0, 6.0, 3.0, 1.5, 1.0, 1.4, 3.5, 6.5, 12.0],
            "k1": [0.1, 0.2, 0.3, 0.45, 0.5, 0.55, 0.7, 0.8, 0.9],
        }
    )
    assert pe.left_ci(0.45, df, 2.0) == 0.45
    assert pe.left_ci(0.1, df, 2.0) == "-inf"
    assert pe.right_ci(0.55, df, 2.0) == 0.55
    assert pe.right_ci(0.9, df, 2.0) == "+inf"

    stats_res = pe.compute_sampled_ple_stats(
        df, min_objval=1.0, cl66_objval=2.0, cl95_objval=4.0, cl99_objval=9.0, logspace=False
    )
    assert stats_res["par_value"] == 0.5
    assert stats_res["min_ci_66"] == 0.45
    assert stats_res["max_ci_66"] == 0.55
    assert stats_res["min_ci_95"] == 0.3
    assert stats_res["max_ci_95"] == 0.7
    assert stats_res["min_ci_99"] == 0.2
    assert stats_res["max_ci_99"] == 0.8


def _write_synthetic_pe_datasets(tmp_path: Path) -> tuple[Path, Path]:
    rng = np.random.default_rng(42)
    n_all = 60
    k1 = np.clip(rng.normal(0.5, 0.12, n_all), 0.05, 2.0)
    k2 = np.clip(rng.normal(0.8, 0.15, n_all), 0.05, 2.0)
    k3 = np.clip(rng.normal(0.2, 0.05, n_all), 0.02, 1.0)
    obj = 1.0 + 20.0 * (k1 - 0.5) ** 2 + 15.0 * (k2 - 0.8) ** 2 + 10.0 * (k3 - 0.2) ** 2

    all_df = pd.DataFrame({"ObjectiveValue": obj, "k1": k1, "k2": k2, "k3": k3})
    best_df = all_df.nsmallest(12, "ObjectiveValue").copy()
    best_df.insert(0, "Estimation", range(1, len(best_df) + 1))

    all_path = tmp_path / "all_fits.csv"
    best_path = tmp_path / "best_fits.csv"
    all_df.to_csv(all_path, sep="\t", index=False)
    best_df.to_csv(best_path, sep="\t", index=False)
    return best_path, all_path


def test_sbpiper_pe_end_to_end(tmp_path: Path) -> None:
    best_path, all_path = _write_synthetic_pe_datasets(tmp_path)
    plots_dir = tmp_path / "pe_plots"
    summary_path = tmp_path / "param_estim_summary.csv"
    ple_details = tmp_path / "param_estim_details.csv"
    best_details = tmp_path / "param_estim_best_fits_details.csv"

    pe.sbpiper_pe(
        model="ir",
        finalfits_filenamein=best_path,
        allfits_filenamein=all_path,
        plots_dir=plots_dir,
        data_point_num=33,
        fileout_param_estim_best_fits_details=best_details,
        fileout_param_estim_details=ple_details,
        fileout_param_estim_summary=summary_path,
        best_fits_percent=75,
        plot_2d_66cl_corr=True,
        plot_2d_95cl_corr=True,
        plot_2d_99cl_corr=True,
        logspace=True,
        scientific_notation=True,
    )

    assert summary_path.is_file()
    assert ple_details.is_file()
    assert best_details.is_file()
    assert (tmp_path / "best_fits_log10_PCA_eigenvalues.csv").is_file()
    assert (tmp_path / "best_fits_log10_PCA_individuals_coord.csv").is_file()
    assert (tmp_path / "best_fits_log10_PCA_variables_coord.csv").is_file()

    for expected_png in (
        "ir_objval_vs_iter.png",
        "ir_eigenvalues.png",
        "ir_contrib_var_PC1.png",
        "ir_individuals_PC1_PC2.png",
        "ir_variables_PC1_PC2.png",
        "ir_biplot_PC1_PC2.png",
        "ir_approx_ple_k1.png",
        "ir_best_fits_k1.png",
        "ir_cl66_fits_k1.png",
        "ir_cl95_fits_k1.png",
        "ir_cl99_fits_k1.png",
        "ir_ple_2d_best_fits_k1_k2.png",
        "ir_ple_2d_cl66_fits_k1_k2.png",
        "ir_ple_2d_cl95_fits_k1_k2.png",
        "ir_ple_2d_cl99_fits_k1_k2.png",
    ):
        assert (plots_dir / expected_png).is_file(), f"Missing {expected_png}"

    # Verify "All" threshold and alternate plot formats work as well
    pe.parameter_density_analysis(
        "ir",
        tmp_path / "all_fits_log10.csv",
        "k1",
        plots_dir,
        "All",
        50,
        summary_path,
        plot_format="svg",
    )
    assert (plots_dir / "ir_all_fits_k1.svg").is_file()
    pe.sampled_2d_ple_analysis(
        "ir",
        tmp_path / "all_fits_log10.csv",
        "k1",
        "k2",
        plots_dir,
        "All",
        50,
        summary_path,
        plot_format="pdf",
    )
    assert (plots_dir / "ir_ple_2d_all_fits_k1_k2.pdf").is_file()


def test_pe_unsuccessful_and_edge_paths(tmp_path: Path) -> None:
    best_path, all_path = _write_synthetic_pe_datasets(tmp_path)
    plots_dir = tmp_path / "plots_err"
    summary_path = tmp_path / "summary.csv"

    # Negative data_point_num raises ValueError
    with pytest.raises(ValueError, match="data_point_num"):
        pe.pe_ds_preproc(all_path, ["k1", "k2", "k3"], logspace=False, all_fits=True, data_point_num=-1)

    with pytest.raises(ValueError, match="data_point_num"):
        pe.sbpiper_pe("ir", best_path, all_path, plots_dir, data_point_num=-5)

    # Empty all_fits raises ValueError
    empty_all = tmp_path / "empty_all.csv"
    empty_all.write_text("ObjectiveValue\tk1\tk2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="at least one parameter set"):
        pe.sbpiper_pe("ir", best_path, empty_all, plots_dir, data_point_num=10)

    # Non-positive entries trigger warning and disable logspace automatically
    nonpos_all = tmp_path / "nonpos_all.csv"
    nonpos_all.write_text("ObjectiveValue\tk1\tk2\n1.0\t-0.1\t0.5\n2.0\t0.2\t0.6\n", encoding="utf-8")
    nonpos_best = tmp_path / "nonpos_best.csv"
    nonpos_best.write_text(
        "Estimation\tObjectiveValue\tk1\tk2\n1\t1.0\t-0.1\t0.5\n2\t2.0\t0.2\t0.6\n", encoding="utf-8"
    )
    with pytest.warns(UserWarning):
        pe.sbpiper_pe(
            "ir_neg",
            nonpos_best,
            nonpos_all,
            tmp_path / "neg_plots",
            data_point_num=10,
            fileout_param_estim_summary=tmp_path / "neg_sum.csv",
            fileout_param_estim_details=tmp_path / "neg_det.csv",
            fileout_param_estim_best_fits_details=tmp_path / "neg_best.csv",
            best_fits_percent=150,  # out of range -> warns and resets to 50
            logspace=True,
        )

    # Invalid threshold warns and returns without writing
    pe.pe_ds_preproc(
        all_path,
        ["k1", "k2", "k3"],
        logspace=False,
        all_fits=True,
        data_point_num=33,
        fileout_param_estim_summary=summary_path,
    )
    with pytest.warns(UserWarning, match="thres should be one of"):
        pe.parameter_density_analysis(
            "ir", all_path, "k1", plots_dir, thres="INVALID", fileout_param_estim_summary=summary_path
        )
    with pytest.warns(UserWarning, match="thres should be one of"):
        pe.sampled_2d_ple_analysis(
            "ir", all_path, "k1", "k2", plots_dir, thres="INVALID", fileout_param_estim_summary=summary_path
        )

    # PCA with only 1 parameter warns and returns cleanly
    one_param = tmp_path / "one_param.csv"
    one_param.write_text("Estimation\tObjVal\tk1\n1\t0.5\t0.1\n2\t0.6\t0.2\n", encoding="utf-8")
    with pytest.warns(UserWarning, match="more than 1 parameter"):
        pe.parameter_pca_analysis("m", one_param, plots_dir)

    # Combine helpers on empty directory return cleanly
    empty_plots = tmp_path / "empty_plots"
    empty_plots.mkdir()
    pe.combine_param_ple_stats(empty_plots, tmp_path / "no_ple.csv")
    pe.combine_param_best_fits_stats(empty_plots, tmp_path / "no_best.csv")
    assert not (tmp_path / "no_ple.csv").exists()
    assert not (tmp_path / "no_best.csv").exists()
