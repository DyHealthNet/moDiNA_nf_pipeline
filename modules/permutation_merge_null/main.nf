process permutation_merge_null {
    conda params.conda_modina_env

    publishDir "${params.out_dir}/permutation", mode: 'copy'

    tag "${params.data_type == 'simulation' ? "sim${meta.id}" : "permutation_null"}"

    input:
        tuple val(meta), path(null_chunks)

    output:
        tuple val(meta), path("${params.data_type == 'simulation' ? "sim${meta.id}_" : ""}permutation_null.csv"), emit: null_file

    script:
    """
        permutation_merge_null.py \\
            --null_files "${null_chunks.collect { it.name }.sort().join(',')}" \\
            --n_permutations ${params.diff_net_analysis.n_permutations} \\
            --output "${params.data_type == 'simulation' ? "sim${meta.id}_" : ""}permutation_null.csv"
    """
}
