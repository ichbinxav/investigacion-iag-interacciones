# WeightLab 21 — audit and experimental codec

22 December 2026. **No new end-to-end 7B run** in this session: CPU only,
restricted network, inadequate disk. WL20 transfer failed for lack of disk;
that archive has not been audited. WL13 and WL19 were inspected and WL19
loss metrics independently recomputed. The previous claim that WL13 reached
3.2 bits with <2% full-model degradation is not supported by this archive.
The 1.27% result was a head-only ablation.

## Executed

- audit.py reproduces losses and paired window bootstrap from original archives;
  also evaluates retrospective single-variant selection, which still does not meet
  the target. No new model execution.
- trellis.py tests exact nearest levels in each coset and alternating fixed-path
  least-squares FP16 scale refinement (four iterations). Same stored scale and
  same code format. Five synthetic distributions and stored residual decoder
  coefficients from WL19 layers 16–27; these coefficients are real auxiliary
  tensors, **not original Qwen weights**.
- tc21.cpp implements this codec in C++. test_kernel.py checks 8192 groups of
  normal inputs at 3 and 4 bits against the actual archived tc19.cpp, asserts
  identical bytes and independent decoder agreement. The encoder is slower,
  and no inference speed or energy measurement was made. Quantization error
  reductions do not establish perplexity or quality improvement.
- run_full.sh is a prepared, syntax-checked, extraction-tested replay of the
  archived WL19 pipeline with the new encoder. Full run has NOT been executed.
  It is a historical-corpus replay, not an external validation. Requires the
  separate original archive, compatible Linux compiler/CPU, NumPy/SciPy,
  network access to Hugging Face, and generous RAM (recommend 64 GiB) and
  disk (35 GiB minimum). Uses archived custom CPU inference, not original QTIP
  kernels or a GPU serving engine. The download uses mutable main; pin and verify
  checkpoint hashes against old manifests for scientific comparison.

## Reproduce performed tests
  python audit.py /directory/containing/WeightLab_13.zip_and_WeightLab_19.zip
  OPENBLAS_NUM_THREADS=2 python trellis.py /path/WeightLab_19.zip results.json
  g++ -O3 -shared -fPIC -fopenmp tc19.cpp -o old.so
  g++ -O3 -shared -fPIC -fopenmp tc21.cpp -o new.so
  OPENBLAS_NUM_THREADS=2 python test_kernel.py "$(pwd)/old.so" "$(pwd)/new.so"

## Next stage
  bash run_full.sh /path/WeightLab_19.zip new-run21-dir

Then compare original and improved codec at matched effective byte counts, against
independent AWQ/GPTQ and real QTIP implementations. Use disjoint calibration
and validation text and untouched external test sets (WikiText, C4 and downstream
reasoning benchmarks), full vocabulary and longer contexts. Require upper paired
95% bound on PPL degradation <=2%; report quality metrics, actual packed size,
latency, tokens/s, peak memory and joules/token with production packed kernels.
Run at least two model families. Do not infer net savings from stored bits or
local reconstruction error. The scale optimization is a conventional technique;
no novelty or patentability claim is made.
