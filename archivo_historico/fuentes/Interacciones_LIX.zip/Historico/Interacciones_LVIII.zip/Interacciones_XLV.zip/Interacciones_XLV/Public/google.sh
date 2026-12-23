cd group_testing-master
sed 's/jax.test_util.JaxTestCase, //' group_testing/group_selectors/group_selectors_test.py > test45.py
sed -i "1i import numpy as _np; _np.NaN=_np.nan" test45.py
sed -i "/^class GroupSelectorsTest/i jax.ops.index_update=lambda x,i,y: x.at[i].set(y)\njax.ops.index_add=lambda x,i,y: x.at[i].add(y)\njax.ops.index=_np.index_exp" test45.py
sed -i "/^class GroupSelectorsTest/i jax.numpy.product=jax.numpy.prod" test45.py
PYTHONPATH=/tmp/pkg:. python3 test45.py
