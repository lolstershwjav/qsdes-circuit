# QS-DES CSV testing project

Files:
- `qsdes.py` — reversible 33-qubit QS-DES implementation and optional Qiskit circuit builder.
- `test_qsdes_csv.py` — runs the CSV through the basis-state circuit logic, validates key fields, and verifies reversibility and workspace reset.
- `transformed_data (1).csv` — supplied testing data.
- `qsdes_test_results.csv` — generated output for each record.

## Run

From this directory:

```bash
python3 qsdes.py
python3 test_qsdes_csv.py
```

To draw the Qiskit circuit, install Qiskit and run:

```bash
python3 -m pip install qiskit
python3 qsdes.py --draw
```

`PASS` means valid input and successful internal reversibility/ancilla checks, **not** independent validation against a known ciphertext. CSV testing uses a classical computational-basis simulation of the same reversible gates, rather than a full quantum statevector simulation.
