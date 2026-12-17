SBpipe Test Suite
=================

All tests are written using ``pytest``.

Test Data Layout
----------------

Test models and Nextflow parameter YAML files are consolidated under ``tests/data/``:

- ``tests/data/copasi/`` — COPASI models and Nextflow configs (sim, ps1, ps2, pe)
- ``tests/data/python/`` — Python ODE model and Nextflow config
- ``tests/data/r/`` — R ODE/SDE/PDE/PE models and Nextflow configs
- ``tests/data/java/`` — Java simulator model and Nextflow config
- ``tests/data/octave/`` — GNU Octave model and Nextflow config

Running Tests
-------------

Run the full test suite::

    pytest --cov=sbpipe

Run only unit tests (no Nextflow or external simulators required)::

    pytest -m "not nextflow"

Run only Nextflow integration tests::

    pytest -m nextflow
