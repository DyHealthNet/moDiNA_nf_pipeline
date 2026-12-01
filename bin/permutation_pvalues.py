#!/usr/bin/env python3
"""Permutation-test p-values of the differential edges: adds the maxT-adjusted p-value 'p_perm' and 'significant'
(p_perm < alpha) to every differential edge file of one metric family (modina.permutation_pvalues), from the
combined null distribution of the run (permutation_merge_null.py). Writes '<prefix>_<metric>_perm_edge_metrics.csv'."""
import argparse

import pandas as pd
import modina

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('--edge_files', type=str, required=True, help='Comma-separated differential edge files')
    parser.add_argument('--edge_metrics', type=str, required=True,
                        help='Comma-separated edge metrics, in the order of --edge_files (empty: placeholder file)')
    parser.add_argument('--null_file', type=str, required=True, help='Combined null distribution of the run')
    parser.add_argument('--alpha', type=float, default=0.05, help='Family-wise error rate for "significant"')
    parser.add_argument('--output_prefix', type=str, default='', help='Prefix for output filenames')
    args = parser.parse_args()

    null = pd.read_csv(args.null_file)

    for edge_file, metric in zip(args.edge_files.split(','), args.edge_metrics.split(',')):
        out = f"{args.output_prefix}_{metric or 'None'}_perm_edge_metrics.csv"
        try:
            edges = pd.read_csv(edge_file, index_col=0)
        except pd.errors.EmptyDataError:
            edges = pd.DataFrame()
        if metric and not edges.empty:
            if metric not in null.columns:
                raise SystemExit(f"No permutation maxima recorded for the edge metric '{metric}'")
            edges = modina.permutation_pvalues(edges, metric, null[metric].to_numpy(), alpha=args.alpha)
            print(f"{metric}: {int(edges['significant'].sum())} of {len(edges)} edges significant "
                  f"(p_perm < {args.alpha}, {len(null)} permutations)")
        edges.to_csv(out, index=True)

    print("Permutation p-values completed successfully")
