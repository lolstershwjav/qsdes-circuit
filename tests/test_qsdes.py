import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "QSDES_CSV_Test"))
from qsdes import input_bits, simulate_basis


def test_published_basis_vectors():
    vectors = [
        ("00010000", "1100010011", "00110011"),
        ("11101100", "0011101100", "11100000"),
        ("10110001", "1001111001", "10011110"),
    ]
    for plaintext, key, expected in vectors:
        assert simulate_basis(plaintext, key) == expected


def test_rejects_invalid_plaintext_width():
    try:
        input_bits("101", 8)
    except ValueError:
        return
    raise AssertionError("invalid width was accepted")


def test_rejects_non_binary_key():
    try:
        input_bits("00000000x1", 10)
    except ValueError:
        return
    raise AssertionError("non-binary key was accepted")
