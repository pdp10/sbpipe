SBpipe Test Suite
=================

All tests are written using ``pytest``.

Test Data Layout
----------------

Test models and Snakemake-ready YAML configurations are consolidated under
``tests/data/``:

- ``tests/data/copasi/`` — COPASI models and Snakemake configs (sim, ps1, ps2, pe)
- ``tests/data/python/`` — Python ODE model and Snakemake config
- ``tests/data/r/`` — R ODE/SDE/PDE/PE models and Snakemake configs
- ``tests/data/java/`` — Java simulator model and Snakemake config
- ``tests/data/octave/`` — GNU Octave model and Snakemake config

Running Tests
-------------

Run the full test suite (unit tests + Snakemake integration tests if tools are installed)::

    pytest

Run only unit tests (no external simulators/R/Snakemake required)::

    pytest -m "not snakemake"

Run only Snakemake workflow integration tests::

    pytest -m snakemake
