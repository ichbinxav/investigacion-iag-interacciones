from Benchmark_Total_Bits_vs_Diff_Size import *
np.random.seed(45);random.seed(45)
for m in [Method.OLS,Method.EXTENDED_HAMMING]:
 for d in [4,16,32]:
    print(m,d,run_trial_total_cells_vs_diff_size(0,256,d,m))
