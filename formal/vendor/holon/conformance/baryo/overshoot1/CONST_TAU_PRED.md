# CONST_TAU_PRED: the predicted constant-frame coefficient, committed BEFORE the constant-frame walk is run

Staked in `CONST_TAU_STAKE.md` (S3b): `a_pred = -sum_k rho_k / z_k^2` with `rho_k = d ln Tr_sym / d ln kappa_k` from `rho_frames` on `edges_geo(512, 0)`, `z_k` the end edge of frame k.
Produced by `cargo run --release -p holon-baryo --example const_tau -- pred` (commit 8b2a8dd; scheduler job 201930-671170, 97 s). The constant-frame ladder `edges_tau` is not used by this
run. The staked value is the n_ref = 1024 column (it differs from 512 by at most 5e-7 of its size at kappa <= 0.5; the column `c_sum` equals the banked `c` of S1 to 1e-5).
`a_tau` (to be measured) is `lim n_M D` with `D = (Tr_RE - Tr_ER)/Tr_sym`, the same sign convention as the banked `c`.

```
PREDICTION (made from the symmetric walk on edges_geo only): a_pred = -sum_k rho_k / z_k^2, rho_k = d ln Tr_sym / d ln kappa_k; c_sum = sum_k rho_k (= banked c, S1).
    K    kappa    a_pred(512)   a_pred(1024)     c_sum(512)    c_sum(1024)
   10   0.0889   -8.249273e-2   -8.249272e-2    2.826011e-1    2.826010e-1
   10   0.1581   -9.840548e-2   -9.840547e-2    3.154863e-1    3.154862e-1
   10   0.2812   -1.008319e-1   -1.008318e-1    2.866820e-1    2.866819e-1
   10   0.5000   -8.544983e-2   -8.544972e-2    1.924487e-1    1.924483e-1
   10   1.0000   -5.009422e-2   -5.009397e-2    4.917863e-2    4.917716e-2
   10   5.0000   -2.159638e-3   -2.159169e-3   -3.536527e-2   -3.537138e-2
   46   0.0889   -2.457543e-1   -2.457548e-1    3.471142e-1    3.471119e-1
   46   0.1581   -2.660377e-1   -2.660384e-1    3.230073e-1    3.230053e-1
   46   0.2812   -2.422261e-1   -2.422264e-1    2.051609e-1    2.051590e-1
   46   0.5000   -1.702001e-1   -1.701993e-1    1.824871e-2    1.824587e-2
   46   1.0000   -5.858556e-2   -5.858332e-2   -1.468504e-1   -1.468529e-1
   46   5.0000    8.008058e-4    8.008190e-4   -2.867761e-2   -2.868098e-2
```
