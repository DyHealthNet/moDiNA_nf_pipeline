#!/usr/bin/env python3
"""Combine the null chunks of a permutation run (permutation_null.py) into one table, checking that every
permutation number from 0 to n_permutations - 1 is present exactly once."""
import argparse

import pandas as pd

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('--null_files', type=str, required=True, help='Comma-separated null chunks of the run')
    parser.add_argument('--n_permutations', type=int, required=True, help='Expected number of permutations')
    parser.add_argument('--output', type=str, required=True, help='Output CSV')
    args = parser.parse_args()

    null = pd.concat([pd.read_csv(f) for f in args.null_files.split(',')], ignore_index=True)
    null = null.sort_values('permutation', ignore_index=True)
    if null['permutation'].tolist() != list(range(args.n_permutations)):
        raise SystemExit(f"Expected the permutations 0-{args.n_permutations - 1} once each, found {len(null)} rows "
                         f"({null['permutation'].nunique()} distinct)")
    null.to_csv(args.output, index=False)
    print(f"Combined {len(null)} permutations")
