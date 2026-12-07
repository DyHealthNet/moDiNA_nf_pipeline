#!/usr/bin/env python3
import argparse
import sys
import pandas as pd
import modina

if __name__ == '__main__':

    """Parse command line arguments for differential edge inference."""
    parser = argparse.ArgumentParser(
        description='Perform differential edge inference between two contexts.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )


    # Network input files
    parser.add_argument('--network_context_1', type=str, required=True,
                        help='Path to network file for context 1')
    parser.add_argument('--network_context_2', type=str, required=True,
                        help='Path to network file for context 2')

    # Metrics
    parser.add_argument('--edge_metrics', type=str, required=True,
                        help='Comma-separated edge-level metrics to compute (e.g., diff-LP,diff-LPxVE); an empty string writes empty placeholder files')


    parser.add_argument('--metric_pvalue', type=str, default='adj-P', choices=['adj-P', 'raw-P'],
                        help='P-value the p-value based scores (P, LP, LPxVE, Z) use: adjusted (adj-P) or '
                             'unadjusted (raw-P). Both are kept in the output either way.')

    # Output
    parser.add_argument('--output_prefix', type=str, required=True,
                        help='Prefix for output files')

    # Context names (used to label the per-context raw-P/adj-P/raw-E columns). Default: derived from
    # the network filenames (e.g. "Male_association_scores.csv" -> "Male").
    parser.add_argument('--name_context_1', type=str, required=False, default=None,
                        help='Name of context 1 (labels its raw-P/adj-P/raw-E columns)')
    parser.add_argument('--name_context_2', type=str, required=False, default=None,
                        help='Name of context 2 (labels its raw-P/adj-P/raw-E columns)')

    args = parser.parse_args()

    import os
    def _derive_name(pth):
        base = os.path.basename(pth)
        for suffix in ('.csv', '_rescaled_association_scores', '_association_scores', '_filtered'):
            base = base.replace(suffix, '')
        return base or 'context'
    name_context_1 = args.name_context_1 or _derive_name(args.network_context_1)
    name_context_2 = args.name_context_2 or _derive_name(args.network_context_2)


    edge_metrics = args.edge_metrics.split(',')

    if edge_metrics != ['']:
        scores1 = pd.read_csv(args.network_context_1)
        scores2 = pd.read_csv(args.network_context_2)

        # Nodes present in only one of the two contexts' networks -- flagged (single observed category, or
        # entirely missing) in that context. compute_diff_edges removes them from both networks to keep the
        # contexts row-aligned (as do the filtering and node inference steps); report them here, where both
        # contexts' scores meet. The variance-explained effect size (VE) needs no separate step: it is a
        # per-context transform of raw-E that compute_diff_edges adds itself.
        removed_nodes = modina.find_flagged_variables(scores1, scores2)
        prefix = f'{args.output_prefix}_' if args.output_prefix else ''
        pd.DataFrame({'label': removed_nodes}).to_csv(f'{prefix}removed_nodes.csv', index=False)

    for metric in edge_metrics:
        if metric == "":
            edge_metric = None
            print("No edge metrics calculated.")
            edges_diff = pd.DataFrame()
            edge_node_stats = pd.DataFrame()
        else:
            edge_metric = metric
            print(f"Starting differential edge inference for {edge_metric}...")

            # Copies, so one metric's computation cannot leak into the next
            edges_diff, edge_node_stats = modina.compute_diff_edges(
                scores1=scores1.copy(),
                scores2=scores2.copy(),
                edge_metric=edge_metric,
                name1=name_context_1,
                name2=name_context_2,
                metric_pvalue=args.metric_pvalue
            )

        edges_diff.to_csv(f'{args.output_prefix}_{edge_metric}_edge_metrics.csv', index=True)
        edge_node_stats.to_csv(f'{args.output_prefix}_{edge_metric}_edge_node_stats.csv', index=True)

    print("Differential edge inference completed successfully")
