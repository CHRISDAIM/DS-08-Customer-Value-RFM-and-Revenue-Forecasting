from cltv import evaluate
import numpy as np

def test_perfect_forecast():
    y=np.array([1,2,3,4,5,6,7,8,9,10])
    score=evaluate(y,y)
    assert score['mae_gbp']==0 and score['aggregate_bias_gbp']==0
    assert score['captured_revenue']['20%']==19/55
