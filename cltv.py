"""Short-horizon value forecasts; not a lifetime or margin estimate."""
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
from retail import ingest,splits,FEATURES
from common import top_indices,save

def evaluate(y,pred):
    return {"mae_gbp":mean_absolute_error(y,pred),"aggregate_bias_gbp":float(np.sum(pred-y)),
            "rmse_gbp":float(np.sqrt(np.mean((pred-y)**2))),
            "captured_revenue":{f"{frac:.0%}":float(y[top_indices(pred,frac)].sum()/y.sum()) for frac in [.05,.1,.2,.3,.5]}}
def main():
    data,p=ingest()
    train,val,test=splits(data)
    fs=[f for f in FEATURES if f!="country"]
    candidates={n:HistGradientBoostingRegressor(loss="poisson",max_iter=120,max_leaf_nodes=n,random_state=17).fit(train[fs],train.gross_30d) for n in [7,15,31]}
    losses={n:mean_absolute_error(val.gross_30d,m.predict(val[fs])) for n,m in candidates.items()}
    best=min(losses,key=losses.get)
    y=test.gross_30d.to_numpy()
    pred=candidates[best].predict(test[fs])
    rows=test.assign(pred=pred,rfm=np.select([(test.recency<20)&(test.frequency>=3),test.recency<30,test.frequency>=3],["active_loyal","recent","repeat_at_risk"],default="low_engagement"))
    segments=rows.groupby("rfm").agg(n=("pred","size"),mean_predicted=("pred","mean"),mean_realized=("gross_30d","mean")).round(2).reset_index().to_dict("records")
    save({"source":p,"test_cohort":"2011-09-01; next 30 days","eligible":len(y),"gross_actual_gbp":y.sum(),"validation_mae_by_leaf_cap":losses,"selected_leaf_cap":best,"methods":{"poisson_boosting":evaluate(y,pred),"30d_run_rate":evaluate(y,test.spend.to_numpy()/4), "global_mean":evaluate(y,np.full(len(y),train.gross_30d.mean()))},"rfm_segments":segments,"monitoring":["calendar drift and new customer's coverage","compare monthly gross revenue bias and 20% capacity capture with the run-rate baseline","pause allocation if two sequential mature cohorts underperform baseline"]})
if __name__=="__main__": main()
