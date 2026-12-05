# Development checks

Use Python 3.10 or newer. From the repository root:

```sh
python3 -m pip install -r requirements-dev.txt
python3 -m ruff check
python3 tools/render_keymap.py --check
python3 tools/dictionaries/prepare.py
```

The normal keyboard setup tool needs only `hidapi`. Serial diagnostics additionally
need `pyserial`; artwork tools need Pillow. Native regression checks also need a
C/C++ compiler. `CC` and `CXX` can select it.

With a west workspace containing the pinned dependencies:

```sh
python3 tools/tests/run_all.py --workspace /path/to/workspace
```

Without an existing workspace, fetch the host-test dependencies as shown in
`.github/workflows/build.yml` and run `python3 tools/tests/run_all.py`.
Missing dependencies fail the checks rather than silently skipping them.
Use `--full` for the longer personal-dictionary power-loss model.

CI prepares pinned factory dictionaries, runs the full host suite and Linux
sanitizers, and builds eight firmware and probe variants. Version tags publish
the four everyday UF2s and the Manager ZIP after checks pass. Ordinary branch
pushes leave published releases in place.


Use focused tests for routine maintenance. The complete test and build matrix
runs in CI. Consult the [benchmark archive](archive/README.md) when investigating
a performance or hardware regression.
