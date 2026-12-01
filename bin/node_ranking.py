#!/usr/bin/env python3
import argparse
import sys
import modina
import pandas as pd


def load_metric_file(path, cache):
    """Load a differential score file; an empty file (placeholder for an unused metric) yields None.
    Files are cached because the configurations of one batch share their input files."""
    if path not in cache:
        try:
            df = pd.read_csv(path, index_col=0)
        except pd.errors.EmptyDataError:
            df = None
        if df is not None and df.empty:
            df = None
        cache[path] = df
    # compute_ranking must not see another configuration's modifications
    return None if cache[path] is None else cache[path].copy()


if __name__ == '__main__':


    """Parse command line arguments for computing rankings."""
    parser = argparse.ArgumentParser(
        description='Compute node rankings from differential networks for a batch of configurations.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    # Configurations: one row per ranking to compute
    parser.add_argument('--config_file', type=str, required=True,
                        help='CSV with columns node_metric, edge_metric, node_file, edge_file, stats_file, output_prefix')
    parser.add_argument('--meta_file', type=str, required=True,
                        help='Path to metadata file')

    # Ranking algorithm
    parser.add_argument('--ranking_algorithm', type=str, required=True,
                        choices=list(modina.RANKING_ALGORITHMS),
                        help='Ranking algorithm to compute')
    parser.add_argument('--pagerank_damping', type=float, default=0.85,
                        help="Damping factor (alpha) of 'PageRank+' and 'PageRank', in [0, 1); ignored by the other algorithms")
    parser.add_argument('--alpha', type=float, default=None,
                        help="With the permutation test: significance level for the 'supported' column (node test with "
                             "adjusted p < alpha, or an edge significant in the permutation test)")

    args = parser.parse_args()

    configs = pd.read_csv(args.config_file, dtype=str, keep_default_na=False)
    meta_df = pd.read_csv(args.meta_file)

    cache = {}
    for config in configs.itertuples(index=False):
        print(f"Computing {args.ranking_algorithm} ranking for node metric '{config.node_metric}' and edge metric '{config.edge_metric}'...")

        # Run ranking computation
        nodes_diff = load_metric_file(config.node_file, cache)
        edges_diff = load_metric_file(config.edge_file, cache)
        ranks = modina.compute_ranking(
            nodes_diff=nodes_diff,
            edges_diff=edges_diff,
            ranking_alg=args.ranking_algorithm,
            meta_file=meta_df.copy(),
            edge_node_stats=load_metric_file(config.stats_file, cache),
            pagerank_damping=args.pagerank_damping
        )

        # Permutation test: nodes supported by their own test or by a significant edge
        if args.alpha is not None and edges_diff is not None and 'significant' in edges_diff.columns:
            ranks['supported'] = modina.supported_nodes(ranks['node'], edges_diff=edges_diff, nodes_diff=nodes_diff,
                                                        alpha=args.alpha).to_numpy()

        ranks.to_csv(f'{config.output_prefix}_ranking.csv', index=False)

    print("Ranking computation completed successfully")
