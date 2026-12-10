<!-- Generated from data/ by scripts/build.py. Do not edit by hand. -->

# Vector Search

Approximate nearest neighbor search, from index design down to the hardware it runs&nbsp;on.

We can split ANN algorithms into three categories: trees, hashes, and graphs. HNSW belongs to graphs, more specifically proximity graphs, where vectors that are close to each other are linked. Quantization methods such as IVF and PQ are often counted as a fourth&nbsp;category.

## Start Here

Read these first, in this&nbsp;order.

1. **STOC&nbsp;1998** · [Approximate Nearest Neighbors: Towards Removing the Curse of Dimensionality](https://doi.org/10.1145/276698.276876)&nbsp;·&nbsp;Indyk&nbsp;and&nbsp;Motwani
2. **TPAMI&nbsp;2011** · [Product Quantization for Nearest Neighbor Search](https://doi.org/10.1109/tpami.2010.57)&nbsp;·&nbsp;Jégou&nbsp;et&nbsp;al.
3. **TPAMI&nbsp;2020** · [Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs](https://doi.org/10.1109/tpami.2018.2889473)&nbsp;·&nbsp;Malkov&nbsp;and&nbsp;Yashunin&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/1603.09320)

## <a id="vector-graph"></a>Graph-Based Indexes

Proximity graphs: construction, routing, disk-resident and streaming indexes, and&nbsp;theory.

- **KDD&nbsp;2026** · [PiPNN: Ultra-Scalable Graph-Based Nearest Neighbor Indexing](https://doi.org/10.1145/3770855.3817891)&nbsp;·&nbsp;Rubel&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2602.21247)
- **NeurIPS&nbsp;2023** · [Worst-case Performance of Popular Approximate Nearest Neighbor Search Implementations: Guarantees and Limitations](https://papers.nips.cc/paper_files/paper/2023/hash/d0ac28b79816b51124fcc804b2496a36-Abstract-Conference.html)&nbsp;·&nbsp;Indyk&nbsp;and&nbsp;Xu&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2310.19126)
- **arXiv&nbsp;2021** · [FreshDiskANN: A Fast and Accurate Graph-Based ANN Index for Streaming Similarity Search](https://arxiv.org/abs/2105.09613)&nbsp;·&nbsp;Singh&nbsp;et&nbsp;al.
- **NeurIPS&nbsp;2019** · [DiskANN: Fast Accurate Billion-point Nearest Neighbor Search on a Single Node](https://papers.nips.cc/paper_files/paper/2019/hash/09853c7fb1d3f8ee67a61b6bf4a7f8e6-Abstract.html)&nbsp;·&nbsp;Subramanya&nbsp;et&nbsp;al.
- **VLDB&nbsp;2019** · [Fast Approximate Nearest Neighbor Search With The Navigating Spreading-out Graph](https://doi.org/10.14778/3303753.3303754)&nbsp;·&nbsp;Fu&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/1707.00143)

## <a id="vector-quantization"></a>Quantization and Partitioning

Hashing, compressed codes, inverted files, and learned&nbsp;partitions.

- **IEEE&nbsp;TBD&nbsp;2026** · [The Faiss Library](https://doi.org/10.1109/tbdata.2025.3618474)&nbsp;·&nbsp;Douze&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2401.08281)
- **ICML&nbsp;2020** · [Accelerating Large-Scale Inference with Anisotropic Vector Quantization](https://proceedings.mlr.press/v119/guo20h.html)&nbsp;·&nbsp;Guo&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/1908.10396)

## <a id="vector-hardware"></a>Hardware-Aware Search

GPUs, CPU caches and SIMD, and kernel&nbsp;fusion.

- **VLDB&nbsp;2026** · [GPU-Native Approximate Nearest Neighbor Search with IVF-RaBitQ: Fast Index Build and Search](https://doi.org/10.14778/3836663.3836701)&nbsp;·&nbsp;Shi&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2602.23999)
- **SIGMOD&nbsp;2025** · [VecFlow: A High-Performance Vector Data Management System for Filtered-Search on GPUs](https://doi.org/10.1145/3749189)&nbsp;·&nbsp;Xi&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2506.00812)
- **ICDE&nbsp;2024** · [CAGRA: Highly Parallel Graph Construction and Approximate Nearest Neighbor Search for GPUs](https://doi.org/10.1109/icde60146.2024.00323)&nbsp;·&nbsp;Ootomo&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2308.15136)
- **ECML&nbsp;PKDD&nbsp;2023** · [cuSLINK: Single-Linkage Agglomerative Clustering on the GPU](https://doi.org/10.1007/978-3-031-43412-9_42)&nbsp;·&nbsp;Nolet&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2306.16354)
- **SC&nbsp;2023** · [Parallel Top-K Algorithms on GPU: A Comprehensive Study and New Methods](https://doi.org/10.1145/3581784.3607062)&nbsp;·&nbsp;Zhang&nbsp;et&nbsp;al.
- **MLSys&nbsp;2022** · [GPU Semiring Primitives for Sparse Neighborhood Methods](https://proceedings.mlsys.org/paper_files/paper/2022/hash/acd593d2db87a799a8d3da5a860c028e-Abstract.html)&nbsp;·&nbsp;Nolet&nbsp;et&nbsp;al.&nbsp;·&nbsp;[arXiv](https://arxiv.org/abs/2104.06357)
- **CIKM&nbsp;2021** · [Fast k-NN Graph Construction by GPU based NN-Descent](https://doi.org/10.1145/3459637.3482344)&nbsp;·&nbsp;Wang&nbsp;et&nbsp;al.

More papers on this topic are in the [long&nbsp;list](long-list.md#vector-search).
