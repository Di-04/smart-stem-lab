from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
BASE=Path(__file__).parent
FEATURES=['moisture','temperature']
def reference(m,t): return int(m < (45 if t >= 30 else 35))
def generate(n,seed):
    rng=np.random.default_rng(seed)
    m=rng.integers(5,96,n); t=rng.integers(15,41,n)
    return pd.DataFrame({'moisture':m,'temperature':t,'pump':[reference(a,b) for a,b in zip(m,t)]})
def train():
    df=pd.read_csv(BASE/'data/train.csv')
    return DecisionTreeClassifier(max_depth=3,random_state=42).fit(df[FEATURES],df.pump)
def predict(model,m,t): return int(model.predict(pd.DataFrame([[m,t]],columns=FEATURES))[0])
def evaluate(model):
    df=pd.read_csv(BASE/'data/test.csv'); p=model.predict(df[FEATURES]); df['prediction']=p; df['correct']=df.pump==p
    metrics={'accuracy':accuracy_score(df.pump,p),'precision':precision_score(df.pump,p,zero_division=0),'recall':recall_score(df.pump,p,zero_division=0),'f1':f1_score(df.pump,p,zero_division=0)}
    return df,metrics,confusion_matrix(df.pump,p,labels=[0,1])
if __name__=='__main__':
    (BASE/'data').mkdir(exist_ok=True)
    train_df=generate(160,14).drop_duplicates(FEATURES)
    test_df=generate(500,71).drop_duplicates(FEATURES).merge(train_df[FEATURES],on=FEATURES,how='left',indicator=True).query('_merge=="left_only"').drop(columns='_merge').head(100)
    train_df.to_csv(BASE/'data/train.csv',index=False); test_df.to_csv(BASE/'data/test.csv',index=False)
    model=train(); df,metrics,cm=evaluate(model); df.to_csv(BASE/'data/evaluation.csv',index=False)
    demo=pd.DataFrame({'moisture':[20,60,40],'temperature':[24,32,34]}); demo['pump']=[reference(m,t) for m,t in zip(demo.moisture,demo.temperature)]; demo.to_csv(BASE/'data/demo.csv',index=False)
