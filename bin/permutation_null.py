#!/usr/bin/env python3
"""Null distribution of the permutation test: for one chunk of permutation numbers, the largest value of every
requested edge metric in the permuted differential networks (modina.permutation_null). Permutation i is seeded with
(seed, i), so the chunks of a run combine to the result of one run over all permutation numbers."""
import argparse

import pandas as pd
import modina

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('--context_file_1', type=str, required=True, help='Observed data of context 1')
    parser.add_argument('--context_file_2', type=str, required=True, help='Observed data of context 2')
    parser.add_argument('--meta_file', type=str, required=True, help='Metadata file (label, type)')
    parser.add_argument('--edge_metrics', type=str, required=True, help='Comma-separated edge metrics to record')
    parser.add_argument('--first', type=int, required=True, help='First permutation number of this chunk')
    parser.add_argument('--last', type=int, required=True, help='Last permutation number of this chunk (inclusive)')
    parser.add_argument('--seed', type=int, required=True, help='Seed of the permutations')
    parser.add_argument('--test_type', type=str, required=True, help='Test type of the context network inference')
    parser.add_argument('--multiple_testing', type=str, required=True, help='Multiple-testing correction (bh or by)')
    parser.add_argument('--nan_value', type=int, required=True, help='Missing-value code of the context data')
    parser.add_argument('--n_min_valid', type=int, default=10, help='Minimum number of samples per pairwise test')
    parser.add_argument('--metric_pvalue', type=str, default='adj-P', choices=['adj-P', 'raw-P'],
                        help='P-value the edge metrics are computed from')
    parser.add_argument('--num_workers', type=int, default=1, help='Number of processes')
    parser.add_argument('--output', type=str, required=True, help='Output CSV')
    args = parser.parse_args()

    null = modina.permutation_null(
        pd.read_csv(args.context_file_1), pd.read_csv(args.context_file_2), pd.read_csv(args.meta_file),
        edge_metrics=args.edge_metrics.split(','), permutations=range(args.first, args.last + 1), seed=args.seed,
        n_jobs=args.num_workers, test_type=args.test_type, correction=args.multiple_testing,
        nan_value=args.nan_value, n_min_valid=args.n_min_valid, metric_pvalue=args.metric_pvalue)
    null.to_csv(args.output, index=False)
    print(f"Permutations {args.first}-{args.last} completed successfully")
