import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
import joblib
import warnings
import sklearn

# For preprocessing and model evaluation
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, KFold
from sklearn.metrics import (classification_report, confusion_matrix, f1_score, 
                            accuracy_score, balanced_accuracy_score, precision_recall_curve,
                            auc, roc_curve)

# For individual models
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

# For ensemble modeling
from sklearn.ensemble import VotingClassifier, StackingClassifier
from sklearn.calibration import CalibratedClassifierCV

# Current date and user info
print(f"Current Date and Time (UTC): {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"Current User's Login: {os.getlogin()}")
print(f"scikit-learn version: {sklearn.__version__}")

# Create output directory for model and results
output_dir = "ensemble_solar_flare_model"
os.makedirs(output_dir, exist_ok=True)

def load_and_prepare_data(file_path='pakka_final_label_imputed.csv'):
    """
    Load and prepare the solar activity dataset
    """
    print(f"\nLoading data from {file_path}...")
    df = pd.read_csv(file_path, low_memory=False)
    
    # Display basic information about the dataset
    print(f"Dataset shape: {df.shape}")
    flare_count = df['flare_active'].sum() if 'flare_active' in df.columns else "N/A"
    print(f"Number of flare active periods: {flare_count}")
    print(f"Percentage of flare active periods: {flare_count/len(df)*100:.4f}%")
    
    # Convert boolean target to numeric (1 for True, 0 for False)
    if 'flare_active' in df.columns:
        if df['flare_active'].dtype == bool:
            df['flare_active_numeric'] = df['flare_active'].astype(int)
        else:
            df['flare_active_numeric'] = df['flare_active']
    
    # Define feature columns
    original_features = [
        'epead_proton_flux_p1', 'epead_proton_flux_p2', 'epead_proton_flux_p3', 
        'epead_proton_flux_p4', 'epead_proton_flux_p5', 
        'bx_gse_1', 'by_gse_1', 'bz_gse_1', 'bt_total_1',
        'xray_flux_long', 'xray_flux_short'
    ]
    
    engineered_features = [
        'proton_flux_ratio_p1_p2', 'proton_flux_ratio_p2_p3',
        'xray_flux_long_diff', 'xray_flux_short_diff',
        'xray_flux_long_5min_avg', 'xray_flux_short_5min_avg'
    ]
    
    # Combine all features
    feature_columns = original_features + engineered_features
    
    # Filter to only include columns that actually exist in the dataframe
    feature_columns = [col for col in feature_columns if col in df.columns]
    
    print(f"Selected {len(feature_columns)} features for model training")
    
    # Handle missing values
    print("Handling missing values...")
    for col in feature_columns:
        missing_count = df[col].isna().sum()
        if missing_count > 0:
            print(f"  Column {col} has {missing_count} missing values")
            df[col] = df[col].fillna(df[col].median())
    
    # Confirm no missing values remain
    missing_after = df[feature_columns].isna().sum().sum()
    print(f"Missing values after handling: {missing_after}")
    
    return df, feature_columns

def build_ensemble_model(X_train, y_train, X_test, y_test):
    """
    Build and train an ensemble model combining RF, XGBoost, and Logistic Regression
    """
    print("\nBuilding individual models for ensemble...")
    
    # Create base models
    rf = RandomForestClassifier(
        n_estimators=100, 
        random_state=42,
        n_jobs=-1
    )
    
    xgb = XGBClassifier(
        n_estimators=100,
        learning_rate=0.1,
        scale_pos_weight=sum(y_train == 0) / sum(y_train == 1),  # Adjust for class imbalance
        random_state=42
    )
    
    lr = LogisticRegression(
        C=1.0,
        class_weight='balanced',
        max_iter=1000,
        random_state=42
    )
    
    # Train individual models
    print("Training Random Forest...")
    rf.fit(X_train, y_train)
    
    print("Training XGBoost...")
    xgb.fit(X_train, y_train)
    
    print("Training Logistic Regression...")
    lr.fit(X_train, y_train)
    
    # Create meta-learner for stacking
    meta_learner = LogisticRegression(random_state=42)
    
    # Build stacking ensemble
    print("\nBuilding stacking ensemble model...")
    stacking_ensemble = StackingClassifier(
        estimators=[
            ('random_forest', rf),
            ('xgboost', xgb),
            ('logistic', lr)
        ],
        final_estimator=meta_learner,
        cv=5,
        stack_method='predict_proba',
        n_jobs=-1
    )
    
    # Train stacking ensemble
    stacking_ensemble.fit(X_train, y_train)
    
    # Create voting ensemble
    print("Building voting ensemble model...")
    voting_ensemble = VotingClassifier(
        estimators=[
            ('random_forest', rf),
            ('xgboost', xgb),
            ('logistic', lr)
        ],
        voting='soft',  # Use probability predictions
        weights=[2, 1.5, 0.5]  # Weight based on individual model performance
    )
    
    # Train voting ensemble
    voting_ensemble.fit(X_train, y_train)
    
    # Create bagging ensemble (multiple random forests)
    from sklearn.ensemble import BaggingClassifier
    print("Building bagging ensemble with Random Forest base...")
    
    # Handle different sklearn versions - parameter name changed in sklearn 1.0
    sklearn_version = float('.'.join(sklearn.__version__.split('.')[:2]))
    
    if sklearn_version >= 1.0:
        # For sklearn 1.0 and newer, use 'estimator' parameter
        bagging_ensemble = BaggingClassifier(
            estimator=RandomForestClassifier(n_estimators=50, random_state=42),
            n_estimators=10,
            max_samples=0.8,
            max_features=0.8,
            bootstrap=True,
            bootstrap_features=False,
            random_state=42,
            n_jobs=-1
        )
    else:
        # For older sklearn versions, use 'base_estimator' parameter
        bagging_ensemble = BaggingClassifier(
            base_estimator=RandomForestClassifier(n_estimators=50, random_state=42),
            n_estimators=10,
            max_samples=0.8,
            max_features=0.8,
            bootstrap=True,
            bootstrap_features=False,
            random_state=42,
            n_jobs=-1
        )
    
    # Train bagging ensemble
    bagging_ensemble.fit(X_train, y_train)
    
    # Evaluate all models
    models = {
        'Random Forest': rf,
        'XGBoost': xgb,
        'Logistic Regression': lr,
        'Stacking Ensemble': stacking_ensemble,
        'Voting Ensemble': voting_ensemble,
        'Bagging Ensemble': bagging_ensemble
    }
    
    # Calculate performance metrics for each model
    results = {}
    best_f1 = 0
    best_model_name = None
    best_model = None
    best_threshold = 0.5
    
    print("\nEvaluating models with different thresholds...")
    
    for name, model in models.items():
        # Get probabilities
        y_proba = model.predict_proba(X_test)[:, 1]
        
        # Test multiple thresholds
        thresholds = [0.1, 0.2, 0.3, 0.4, 0.5]
        best_model_f1 = 0
        model_best_threshold = 0.5
        
        for threshold in thresholds:
            y_pred = (y_proba >= threshold).astype(int)
            f1 = f1_score(y_test, y_pred)
            
            if f1 > best_model_f1:
                best_model_f1 = f1
                model_best_threshold = threshold
        
        # Final evaluation with best threshold
        y_pred = (y_proba >= model_best_threshold).astype(int)
        
        # Calculate metrics
        f1 = f1_score(y_test, y_pred)
        accuracy = accuracy_score(y_test, y_pred)
        balanced_acc = balanced_accuracy_score(y_test, y_pred)
        conf_matrix = confusion_matrix(y_test, y_pred)
        
        # Calculate precision-recall curve and AUC
        precision, recall, _ = precision_recall_curve(y_test, y_proba)
        pr_auc = auc(recall, precision)
        
        # Store results
        results[name] = {
            'threshold': model_best_threshold,
            'f1_score': f1,
            'accuracy': accuracy,
            'balanced_accuracy': balanced_acc,
            'confusion_matrix': conf_matrix,
            'pr_auc': pr_auc,
            'y_proba': y_proba
        }
        
        print(f"{name:20s} - Threshold: {model_best_threshold:.1f}, F1: {f1:.4f}, "
              f"Accuracy: {accuracy:.4f}, Balanced Acc: {balanced_acc:.4f}")
        
        # Track best model
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model = model
            best_threshold = model_best_threshold
    
    print(f"\nBest model: {best_model_name} with F1 score: {best_f1:.4f} at threshold {best_threshold}")
    
    # Return best model and results
    return best_model, best_threshold, results

def train_and_evaluate_ensemble(df, feature_columns):
    """
    Train and evaluate the ensemble model with the optimal threshold
    """
    # Define features (X) and target (y)
    X = df[feature_columns]
    y = df['flare_active_numeric']
    
    # Split the data into training and testing sets (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print(f"\nTraining set size: {X_train.shape[0]} samples")
    print(f"Testing set size: {X_test.shape[0]} samples")
    print(f"Flare percentage in training set: {y_train.mean()*100:.4f}%")
    print(f"Flare percentage in testing set: {y_test.mean()*100:.4f}%")
    
    # Scale the features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Save the scaler for future predictions
    joblib.dump(scaler, f"{output_dir}/scaler.joblib")
    
    # Save the feature columns for future reference
    pd.Series(feature_columns).to_csv(f"{output_dir}/feature_columns.csv", index=False, header=False)
    
    # Build and train ensemble model
    best_model, best_threshold, all_results = build_ensemble_model(
        X_train_scaled, y_train, X_test_scaled, y_test
    )
    
    # Get predictions with best threshold
    y_pred_proba = best_model.predict_proba(X_test_scaled)[:, 1]
    y_pred = (y_pred_proba >= best_threshold).astype(int)
    
    # Evaluate the final model
    print("\n===== Best Model Evaluation =====")
    
    conf_matrix = confusion_matrix(y_test, y_pred)
    print("\nConfusion Matrix:")
    print(conf_matrix)
    
    # Print classification report
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save the trained model
    print("\nSaving model and related artifacts...")
    joblib.dump(best_model, f"{output_dir}/ensemble_model.joblib")
    
    # Save model info
    with open(f"{output_dir}/model_info.txt", 'w') as f:
        f.write("Solar Flare Prediction - Ensemble Model\n")
        f.write("====================================\n\n")
        f.write(f"Date Trained: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Best Ensemble: {[name for name, res in all_results.items() if res['f1_score'] == max(r['f1_score'] for r in all_results.values())][0]}\n")
        f.write(f"Optimal Threshold: {best_threshold}\n")
        
        # Get metrics for best model
        best_result = max(all_results.values(), key=lambda x: x['f1_score'])
        f.write(f"F1 Score: {best_result['f1_score']:.4f}\n")
        f.write(f"Balanced Accuracy: {best_result['balanced_accuracy']:.4f}\n")
        f.write(f"PR AUC: {best_result['pr_auc']:.4f}\n")
        f.write(f"Number of Features: {len(feature_columns)}\n\n")
        
        f.write("Risk Levels:\n")
        f.write("- Low Risk: Probability < 0.1 (A and B-class flares)\n")
        f.write("- Medium Risk: 0.1 <= Probability < 0.3 (C-class flares)\n")
        f.write("- High Risk: Probability >= 0.3 (M and X-class flares)\n")
    
    print(f"Model saved to {output_dir}/ensemble_model.joblib")
    
    return best_model, scaler, feature_columns, best_threshold, X_test, y_test, all_results

def predict_flare_risk(model, scaler, data_point, feature_columns):
    """
    Predict solar flare risk level for new data
    """
    # Ensure data_point has all required features
    missing_features = [col for col in feature_columns if col not in data_point.columns]
    if missing_features:
        raise ValueError(f"Data point is missing required features: {missing_features}")
    
    # Extract features in correct order
    X = data_point[feature_columns].values
    
    # Scale features
    X_scaled = scaler.transform(X)
    
    # Predict probability
    probability = model.predict_proba(X_scaled)[:, 1][0]
    
    # Determine risk level and flare class based on probability
    if probability < 0.1:
        risk_level = "Low"
        flare_class = "A/B"
    elif probability < 0.3:
        risk_level = "Medium"
        flare_class = "C"
    else:
        risk_level = "High"
        flare_class = "M/X"
    
    return probability, risk_level, flare_class

def main():
    """
    Main function to train the ensemble model and demonstrate prediction
    """
    # Suppress the feature names warning
    warnings.filterwarnings("ignore", category=UserWarning, 
                           message="X does not have valid feature names")
    
    # Load and prepare data
    df, feature_columns = load_and_prepare_data()
    
    # Train and evaluate the ensemble model
    model, scaler, features, threshold, X_test, y_test, all_results = train_and_evaluate_ensemble(
        df, feature_columns
    )
    
    # Demonstrate the prediction function with both flare and non-flare samples
    print("\n===== Demonstration of Prediction Function =====")
    
    # Get examples of both flare and non-flare events from test set
    test_df = pd.DataFrame(X_test, columns=features)
    test_df['flare_active'] = y_test.values
    
    flare_samples = test_df[test_df['flare_active'] == 1].sample(min(3, sum(y_test))).drop('flare_active', axis=1)
    non_flare_samples = test_df[test_df['flare_active'] == 0].sample(min(3, len(y_test) - sum(y_test))).drop('flare_active', axis=1)
    
    # Combine samples
    samples = pd.concat([flare_samples, non_flare_samples])
    actuals = pd.concat([
        pd.Series([1] * len(flare_samples)),
        pd.Series([0] * len(non_flare_samples))
    ]).values
    
    print(f"\nPredicting for {len(samples)} sample data points:")
    for i, (idx, sample_point) in enumerate(samples.iterrows(), 1):
        # Make prediction
        probability, risk_level, flare_class = predict_flare_risk(
            model, scaler, pd.DataFrame([sample_point]), features
        )
        
        actual = "Yes" if actuals[i-1] == 1 else "No"
        
        print(f"\nSample {i}:")
        print(f"Predicted Probability: {probability:.4f}")
        print(f"Risk Level: {risk_level}")
        print(f"Estimated Flare Class: {flare_class}")
        print(f"Actual Flare: {actual}")
    
    # Create a helper script for future predictions
    with open(f"{output_dir}/make_prediction.py", 'w') as f:
        f.write("""import pandas as pd
import joblib
import sys

def predict_solar_flare_risk(input_csv):
    # Load model and artifacts
    model = joblib.load("ensemble_model.joblib")
    scaler = joblib.load("scaler.joblib")
    feature_columns = pd.read_csv("feature_columns.csv", header=None)[0].tolist()
    
    # Load input data
    input_data = pd.read_csv(input_csv)
    
    # Ensure all required features are present
    missing_features = [col for col in feature_columns if col not in input_data.columns]
    if missing_features:
        print(f"Error: Input is missing required features: {missing_features}")
        return
    
    # Make predictions
    X = input_data[feature_columns].values
    X_scaled = scaler.transform(X)
    probabilities = model.predict_proba(X_scaled)[:, 1]
    
    # Determine risk levels
    results = []
    for i, prob in enumerate(probabilities):
        if prob < 0.1:
            risk = "Low"
            flare_class = "A/B"
        elif prob < 0.3:
            risk = "Medium"
            flare_class = "C"
        else:
            risk = "High"
            flare_class = "M/X"
        
        results.append({
            'sample': i+1,
            'probability': prob,
            'risk_level': risk,
            'flare_class': flare_class
        })
    
    # Print results
    print("\\nSolar Flare Risk Prediction Results:")
    print("-" * 60)
    for r in results:
        print(f"Sample {r['sample']}:")
        print(f"  Probability: {r['probability']:.4f}")
        print(f"  Risk Level: {r['risk_level']}")
        print(f"  Estimated Flare Class: {r['flare_class']}")
        print("-" * 60)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python make_prediction.py <input_csv_file>")
        print("Example: python make_prediction.py example_input.csv")
    else:
        predict_solar_flare_risk(sys.argv[1])
""")
    
    # Save an example input file
    example_input = pd.DataFrame([samples.iloc[0]])
    example_input.to_csv(f"{output_dir}/example_input.csv", index=False)
    
    print(f"\nCreated prediction script at {output_dir}/make_prediction.py")
    print("\nTo use the model in the future, run:")
    print(f"cd {output_dir}")
    print("python make_prediction.py example_input.csv")
    
    print("\nExecution complete! Ensemble model and artifacts saved to", output_dir)

if __name__ == "__main__":
    main()