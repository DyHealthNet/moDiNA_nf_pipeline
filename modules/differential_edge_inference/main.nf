process differential_edge_inference {
    conda params.conda_modina_env

    publishDir "${params.out_dir}/differential_edge_inference", mode: 'symlink'

    // One job per metric family (diff, sum, none) computes all of its requested edge metrics
    tag "${params.data_type == 'simulation' ? "sim${meta.id}_" : ""}${meta.edge_family}"

    input:
        tuple val(meta), path(network_context_1), path(network_context_2)

    output: // one file pair per metric in meta.edge_metrics; main.nf splits them back into per-metric tuples
        tuple val(meta), path("*_edge_metrics.csv"), path("*_edge_node_stats.csv"), emit: edge_metrics
        // Nodes flagged in only one context and removed from both networks (written by every job that computes
        // edge metrics; identical across the metric families of one dataset)
        tuple val(meta), path("*removed_nodes.csv"), optional: true, emit: removed_nodes

    script:
    """
        differential_edge_inference.py \
            --network_context_1 "${network_context_1}" \
            --network_context_2 "${network_context_2}" \
            --edge_metrics "${meta.edge_metrics.join(',')}" \
            --metric_pvalue "${params.diff_net_analysis.metric_pvalue ?: 'adj-P'}" \
            --name_context_1 "${params.name_context_1}" \
            --name_context_2 "${params.name_context_2}" \
            --output_prefix "${params.data_type == 'simulation' ? "sim${meta.id}" : ""}"
    """
    
}
