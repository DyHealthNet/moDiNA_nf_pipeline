process permutation_null {
    conda params.conda_modina_env

    // One job per chunk of permutation numbers; the chunks of a run are combined by permutation_merge_null
    tag "${params.data_type == 'simulation' ? "sim${meta.id}_" : ""}permutations_${meta.first}-${meta.last}"

    input:
        tuple val(meta), path(file_context_1), path(file_context_2), path(file_meta), val(edge_metrics)

    output:
        tuple val(meta), path("permutation_null_${meta.first}-${meta.last}.csv"), emit: null_chunk

    script:
    def dna = params.diff_net_analysis
    def n_min_valid_arg = dna.n_min_valid != null ? "--n_min_valid ${dna.n_min_valid}" : ""
    """
        permutation_null.py \\
            --context_file_1 "${file_context_1}" \\
            --context_file_2 "${file_context_2}" \\
            --meta_file "${file_meta}" \\
            --edge_metrics "${edge_metrics.join(',')}" \\
            --first ${meta.first} \\
            --last ${meta.last} \\
            --seed ${dna.permutation_seed != null ? dna.permutation_seed : 1} \\
            --test_type "${dna.test_type}" \\
            --multiple_testing "${dna.multiple_testing}" \\
            --nan_value "${dna.nan_value}" \\
            ${n_min_valid_arg} \\
            --metric_pvalue "${dna.metric_pvalue ?: 'adj-P'}" \\
            --num_workers ${task.cpus} \\
            --output "permutation_null_${meta.first}-${meta.last}.csv"
    """
}
