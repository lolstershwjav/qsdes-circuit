# QS-DES Reversible Quantum Circuit

A Qiskit circuit builder and basis-state simulator for an educational two-round Simplified DES (S-DES) construction. The implementation builds reversible gates, exposes fixed-key and key-superposition circuit modes, and checks that workspace and input registers are restored after basis simulation.

## Layout

- `QSDES_CSV_Test/qsdes.py` — reversible circuit construction and basis simulation
- `QSDES_CSV_Test/test_qsdes_csv.py` — CSV-driven test harness
- `QSDES_CSV_Test/transformed_data (1).csv` — supplied test vectors
- `tests/test_qsdes.py` — focused regression tests

## Run

```bash
python QSDES_CSV_Test/qsdes.py
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Install Qiskit only if you need to build or draw the circuit with `build_circuit`; the basis-state simulator and regression tests use the Python standard library.

## Scope and limitations

S-DES is a toy educational cipher and is not secure for protecting data. This circuit is a research/learning artifact, not production cryptography. The included CSV is a test fixture; inspect its provenance before redistributing it. The repository contains historical generated outputs and bytecode from earlier experiments; new generated outputs and caches are ignored, but existing tracked artifacts have not been removed.

## Security

See [SECURITY.md](SECURITY.md). Do not use this toy cipher for real secrets.
