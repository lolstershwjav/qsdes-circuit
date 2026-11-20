"""Test the existing qsdes.py implementation against transformed_data CSV."""
import argparse
import csv
from pathlib import Path
from qsdes import simulate_basis


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='transformed_data (1).csv')
    parser.add_argument('--output', default='qsdes_test_results.csv')
    args = parser.parse_args()
    rows = []
    with open(args.input, newline='', encoding='utf-8-sig') as source:
        reader = csv.DictReader(source)
        required = {'sdes_plaintext', 'sdes_plaintext_bin', 'sdes_key_int', 'sdes_key_bin'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f'Missing CSV columns: {required - set(reader.fieldnames or [])}')
        for number, row in enumerate(reader, 2):
            try:
                plaintext = row['sdes_plaintext_bin'].strip().zfill(8)
                key = row['sdes_key_bin'].strip().zfill(10)
                if len(plaintext) != 8 or set(plaintext) - {'0','1'}:
                    raise ValueError('Invalid 8-bit plaintext')
                if len(key) != 10 or set(key) - {'0','1'}:
                    raise ValueError('Invalid 10-bit key')
                if int(key, 2) != int(row['sdes_key_int']):
                    raise ValueError('Key binary/decimal mismatch')
                ciphertext = simulate_basis(plaintext, key)
                row.update(plaintext_8bit=plaintext, key_10bit=key,
                           ciphertext_bin=ciphertext,
                           ciphertext_int=int(ciphertext, 2),
                           status='PASS', error='')
            except Exception as exc:
                row.update(plaintext_8bit='', key_10bit='', ciphertext_bin='',
                           ciphertext_int='', status='FAIL', error=str(exc))
            rows.append(row)
    fields = ['sdes_plaintext', 'sdes_plaintext_bin', 'sdes_key_int', 'sdes_key_bin',
              'plaintext_8bit', 'key_10bit', 'ciphertext_bin', 'ciphertext_int', 'status', 'error']
    with open(args.output, 'w', newline='', encoding='utf-8') as dest:
        writer = csv.DictWriter(dest, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    passed = sum(r['status'] == 'PASS' for r in rows)
    print(f'Tested {len(rows)} records: {passed} PASS, {len(rows)-passed} FAIL')
    print(f'Results: {Path(args.output).resolve()}')


if __name__ == '__main__':
    main()
