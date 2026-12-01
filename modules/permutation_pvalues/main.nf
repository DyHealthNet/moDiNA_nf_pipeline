process permutation_pvalues {
    conda params.conda_modina_env

    publishDir "${params.out_dir}/permutation", mode: 'symlink', pattern: '*_perm_edge_metrics.csv'

    // One job per edge metric family, like differential_edge_inference
    tag "${params.data_type == 'simulation' ? "sim${meta.id}_" : ""}${meta.edge_family}"

    input:
        tuple val(meta), path(edge_files), path(edge_node_stats), path(null_file)

    output: // same tuple shape as differential_edge_inference; the per-node edge statistics are unchanged
        tuple val(meta), path("*_perm_edge_metrics.csv"), path("*_edge_node_stats.csv", includeInputs: true), emit: edge_metrics

    script:
    def prefix = params.data_type == 'simulation' ? "sim${meta.id}" : ""
    // Edge files in the order of meta.edge_metrics (names as written by differential_edge_inference.py)
    def ordered = meta.edge_metrics.collect { m -> "${prefix}_${m ?: 'None'}_edge_metrics.csv" }
    """
        permutation_pvalues.py \\
            --edge_files "${ordered.join(',')}" \\
            --edge_metrics "${meta.edge_metrics.join(',')}" \\
            --null_file "${null_file}" \\
            --alpha ${params.diff_net_analysis.alpha != null ? params.diff_net_analysis.alpha : 0.05} \\
            --output_prefix "${prefix}"
    """
}
