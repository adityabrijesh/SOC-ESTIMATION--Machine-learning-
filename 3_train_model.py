import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import root_mean_squared_error, mean_absolute_error
import joblib 

print("Loading master_training_data.csv...")
try:
    df = pd.read_csv('master_training_data.csv')
except FileNotFoundError:
    print("Error: master_training_data.csv not found!")
    exit()

# Features must match the order in your Live Dashboard script!
features = ['Voltage_measured', 'V_smooth', 'Current_measured', 'Temperature_measured']
X = df[features]
y = df['True_SOC']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("Training the Random Forest Brain... (Increased trees for better accuracy)")
# Increased n_estimators to 50 for a smoother prediction curve
rf_model = RandomForestRegressor(n_estimators=50, max_depth=12, n_jobs=-1, random_state=42)
rf_model.fit(X_train, y_train)

print("\n--- Model Evaluation ---")
predictions = rf_model.predict(X_test)

rmse = root_mean_squared_error(y_test, predictions)
mae = mean_absolute_error(y_test, predictions)

print(f"RMSE (Error Margin): {rmse:.2f}%")
print(f"MAE (Avg Deviation): {mae:.2f}%")

# --- FEATURE IMPORTANCE (Great for your project report!) ---
print("\n--- Feature Importance ---")
for name, importance in zip(features, rf_model.feature_importances_):
    print(f"{name}: {importance:.4f}")

# Save the model
joblib.dump(rf_model, 'soc_model.pkl')
print("\nSUCCESS: 'soc_model.pkl' created. Now run your Dashboard script!")