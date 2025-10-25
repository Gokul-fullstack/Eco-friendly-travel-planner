import numpy as np
from sklearn.ensemble import RandomForestRegressor
from joblib import dump
import os

print("Training model...")
np.random.seed(0)
n = 200
distance = np.random.uniform(5, 3000, size=n)
transport = np.random.choice([0,1,2,3,4], size=n)
hotel = np.random.choice([0,1,2], size=n)
activity = np.random.choice([0,1,2], size=n)
user_pref = np.random.uniform(0,1,size=n)
base = 100 - (distance / 50)
transport_factor = np.select([transport==0, transport==1, transport==2, transport==3, transport==4],
                             [20,10,5,-10,-30])
hotel_factor = np.select([hotel==0, hotel==1, hotel==2],[10,0,-10])
activity_factor = np.select([activity==0, activity==1, activity==2],[5,0,-5])
eco_score = base + transport_factor + hotel_factor + activity_factor + (user_pref*10)
eco_score = np.clip(eco_score + np.random.normal(0,5,size=n), 0, 100)
X = np.vstack([distance, transport, hotel, activity, user_pref]).T
model = RandomForestRegressor(n_estimators=50, random_state=0)
model.fit(X, eco_score)
dump(model, os.path.join(os.path.dirname(__file__), "model.joblib"))
print("Saved model.joblib")