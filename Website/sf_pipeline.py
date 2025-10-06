# ================================
# SF PIPELINE - SALES FORECASTING
# ================================
# This module implements the SF pipeline
# with Ridge Regression as the best performing model (R² = 0.979)

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, mean_absolute_percentage_error
import warnings
warnings.filterwarnings('ignore')

class SFForecaster:
    """
    Implementation of SF pipeline with Ridge Regression
    """
    
    def __init__(self):
        self.model = Ridge(alpha=1.0)
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_cols = [
            'Month_num', 'Year', 'Quarter', 'Is_Holiday_Season', 'Is_Q4',
            'Sales_sum_lag1', 'Sales_sum_lag3', 'Sales_roll3', 'Sales_trend',
            'Sales_mean', 'Sales_count', 'Sales_std'
        ]
        self.category_columns = []
        
    def preprocess_data(self, df):
        """
        Step 1 & 2: Data cleaning and preparation (exact same as notebook)
        """
        print("🧹 Data Cleaning & Preparation")
        
        # Convert date columns
        df = df.copy()
        if 'Order Date' in df.columns:
            df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True, errors='coerce')
        elif 'Order_Date' in df.columns:
            df['Order Date'] = pd.to_datetime(df['Order_Date'], dayfirst=True, errors='coerce')
        
        # Fill missing Sales with 0 (if any)
        if 'Sales' in df.columns:
            df['Sales'] = df['Sales'].fillna(0)
        elif 'Revenue' in df.columns:
            df['Sales'] = df['Revenue'].fillna(0)
        
        # Map Sub-Category column
        if 'Sub-Category' in df.columns:
            category_col = 'Sub-Category'
        elif 'Product_Category' in df.columns:
            category_col = 'Product_Category'
        else:
            raise ValueError("No valid category column found")
        
        # Keep only relevant columns for modeling
        df_model = df[['Order Date', 'Sales', category_col]].copy()
        df_model = df_model.rename(columns={category_col: 'Sub-Category'})
        
        print(f"✅ Dataset ready for feature engineering: {df_model.shape}")
        return df_model
    
    def feature_engineering(self, df_model):
        """
        Step 3: Enhanced time series feature engineering (exact same as notebook)
        """
        print("🔧 Feature Engineering & Data Enhancement")
        
        # Copy for safety
        df_enhanced = df_model.copy()
        
        # Identify top 5 categories by record count
        top_categories = df_enhanced['Sub-Category'].value_counts().head(5).index
        print(f"🏷️ Top 5 Sub-Categories: {list(top_categories)}")
        
        enhanced_data = []
        
        for category in top_categories:
            cat_data = df_enhanced[df_enhanced['Sub-Category'] == category].copy()
            
            # Monthly aggregation
            cat_data['YearMonth'] = cat_data['Order Date'].dt.to_period('M')
            monthly_stats = cat_data.groupby('YearMonth').agg({
                'Sales': ['sum', 'mean', 'count', 'std'],
                'Order Date': 'first'
            }).reset_index()
            
            # Flatten column names
            monthly_stats.columns = ['YearMonth', 'Sales_sum', 'Sales_mean', 'Sales_count', 'Sales_std', 'Order_Date']
            
            # Convert period to timestamp
            monthly_stats['Month'] = monthly_stats['YearMonth'].dt.to_timestamp()
            monthly_stats['Category'] = category
            
            # Time features
            monthly_stats['Month_num'] = monthly_stats['Month'].dt.month
            monthly_stats['Year'] = monthly_stats['Month'].dt.year
            monthly_stats['Quarter'] = monthly_stats['Month'].dt.quarter
            monthly_stats['Is_Holiday_Season'] = monthly_stats['Month_num'].isin([11,12]).astype(int)
            monthly_stats['Is_Q4'] = (monthly_stats['Quarter'] == 4).astype(int)
            
            # Lag features
            if len(monthly_stats) >= 4:
                monthly_stats['Sales_sum_lag1'] = monthly_stats['Sales_sum'].shift(1)
                monthly_stats['Sales_sum_lag3'] = monthly_stats['Sales_sum'].shift(3)
                monthly_stats['Sales_roll3'] = monthly_stats['Sales_sum'].rolling(3, min_periods=1).mean()
                monthly_stats['Sales_trend'] = monthly_stats['Sales_sum'] - monthly_stats['Sales_sum_lag1']
            else:
                monthly_stats['Sales_sum_lag1'] = 0
                monthly_stats['Sales_sum_lag3'] = 0
                monthly_stats['Sales_roll3'] = monthly_stats['Sales_sum']
                monthly_stats['Sales_trend'] = 0
            
            enhanced_data.append(monthly_stats)
        
        # Combine all categories
        final_data = pd.concat(enhanced_data, ignore_index=True)
        final_data = final_data.fillna(0).replace([np.inf, -np.inf], 0)
        
        print(f"✅ Enhanced dataset ready: {final_data.shape}")
        print(f"📅 Date range: {final_data['Month'].min()} to {final_data['Month'].max()}")
        print(f"🏷️ Categories: {final_data['Category'].nunique()}")
        
        # Prepare features for modeling
        feature_cols = [col for col in self.feature_cols if col in final_data.columns]
        
        # One-hot encode category
        category_dummies = pd.get_dummies(final_data['Category'], prefix='Cat')
        self.category_columns = category_dummies.columns.tolist()
        
        X = pd.concat([final_data[feature_cols], category_dummies], axis=1)
        y = final_data['Sales_sum']
        
        print(f"🔧 Feature matrix: {X.shape}")
        print(f"📊 Target range: ${y.min():.0f} - ${y.max():.0f}")
        
        return X, y, final_data
    
    def train_model(self, X, y):
        """
        Step 4 & 5: Data split, scaling and training with Ridge Regression
        """
        print("📊 Training Ridge Regression Model")
        
        # Train-test split (exact same as notebook)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, shuffle=True
        )
        
        print(f"📊 Training set: {X_train.shape}")
        print(f"📊 Test set: {X_test.shape}")
        
        # Scale the data (Ridge requires scaling)
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train the Ridge model
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        
        # Calculate metrics
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        mape = mean_absolute_percentage_error(y_test, y_pred) * 100
        
        print(f"🏆 Ridge Regression Performance:")
        print(f"📊 R² Score: {r2:.4f}")
        print(f"💰 MAE: ${mae:.0f}")
        print(f"📏 RMSE: ${rmse:.0f}")
        print(f"📈 MAPE: {mape:.2f}%")
        
        self.is_trained = True
        return {
            'r2': r2,
            'mae': mae,
            'rmse': rmse,
            'mape': mape
        }
    
    def fit(self, df):
        """
        Complete pipeline: preprocess -> feature engineering -> training
        """
        print("🚀 Starting SF Pipeline Training")
        print("="*60)
        
        # Step 1-2: Preprocessing
        df_model = self.preprocess_data(df)
        
        # Step 3: Feature Engineering
        X, y, final_data = self.feature_engineering(df_model)
        
        # Step 4-5: Training
        metrics = self.train_model(X, y)
        
        # Store data for prediction
        self.final_data = final_data
        self.feature_columns = X.columns.tolist()
        
        print("✅ SF Pipeline Training Complete!")
        return metrics
    
    def predict_category(self, category_name, months_ahead=1):
        """
        Predict sales for a specific category using the trained model
        """
        if not self.is_trained:
            raise ValueError("Model must be trained first. Call fit() method.")
        
        # Filter data for the specific category
        category_data = self.final_data[self.final_data['Category'] == category_name].copy()
        
        if len(category_data) == 0:
            raise ValueError(f"Category '{category_name}' not found in training data")
        
        # Get the latest data point
        latest_data = category_data.nlargest(1, 'Month').iloc[0]
        
        predictions = []
        current_data = latest_data.copy()
        
        for month in range(months_ahead):
            # Create next month's features
            next_month = current_data['Month'] + pd.DateOffset(months=1)
            
            # Time features
            month_num = next_month.month
            year = next_month.year
            quarter = next_month.quarter
            is_holiday = 1 if month_num in [11, 12] else 0
            is_q4 = 1 if quarter == 4 else 0
            
            # Prepare feature vector
            feature_dict = {
                'Month_num': month_num,
                'Year': year,
                'Quarter': quarter,
                'Is_Holiday_Season': is_holiday,
                'Is_Q4': is_q4,
                'Sales_sum_lag1': current_data['Sales_sum'],
                'Sales_sum_lag3': current_data.get('Sales_sum_lag3', current_data['Sales_sum']),
                'Sales_roll3': current_data.get('Sales_roll3', current_data['Sales_sum']),
                'Sales_trend': current_data.get('Sales_trend', 0),
                'Sales_mean': current_data['Sales_mean'],
                'Sales_count': current_data['Sales_count'],
                'Sales_std': current_data['Sales_std']
            }
            
            # Add category dummies
            for cat_col in self.category_columns:
                if cat_col == f'Cat_{category_name}':
                    feature_dict[cat_col] = 1
                else:
                    feature_dict[cat_col] = 0
            
            # Create feature vector in correct order
            feature_vector = [feature_dict.get(col, 0) for col in self.feature_columns]
            feature_vector = np.array(feature_vector).reshape(1, -1)
            
            # Scale and predict
            feature_vector_scaled = self.scaler.transform(feature_vector)
            prediction = self.model.predict(feature_vector_scaled)[0]
            
            predictions.append({
                'month': next_month,
                'predicted_sales': max(0, prediction),  # Ensure non-negative
                'month_name': next_month.strftime('%B %Y')
            })
            
            # Update current_data for next iteration
            current_data = current_data.copy()
            current_data['Month'] = next_month
            current_data['Sales_sum'] = prediction
            current_data['Sales_sum_lag1'] = current_data['Sales_sum']
        
        return predictions
    
    def get_category_insights(self, category_name):
        """
        Get insights about a specific category from training data
        """
        if not self.is_trained:
            raise ValueError("Model must be trained first. Call fit() method.")
        
        category_data = self.final_data[self.final_data['Category'] == category_name].copy()
        
        if len(category_data) == 0:
            raise ValueError(f"Category '{category_name}' not found in training data")
        
        # Calculate insights
        total_months = len(category_data)
        avg_monthly_sales = category_data['Sales_sum'].mean()
        sales_trend = category_data['Sales_trend'].mean()
        
        # Seasonal analysis
        seasonal_data = category_data.groupby('Month_num')['Sales_sum'].mean()
        strongest_months = seasonal_data.nlargest(2).index.tolist()
        weakest_months = seasonal_data.nsmallest(2).index.tolist()
        
        # Convert month numbers to names
        month_names = {1: 'January', 2: 'February', 3: 'March', 4: 'April',
                      5: 'May', 6: 'June', 7: 'July', 8: 'August', 
                      9: 'September', 10: 'October', 11: 'November', 12: 'December'}
        
        strongest_month_names = [month_names[m] for m in strongest_months]
        weakest_month_names = [month_names[m] for m in weakest_months]
        
        return {
            'category': category_name,
            'total_months_data': total_months,
            'avg_monthly_sales': avg_monthly_sales,
            'sales_trend': sales_trend,
            'strongest_months': strongest_months,
            'weakest_months': weakest_months,
            'strongest_month_names': strongest_month_names,
            'weakest_month_names': weakest_month_names,
            'date_range': {
                'start': category_data['Month'].min(),
                'end': category_data['Month'].max()
            }
        }

# Global forecaster instance
sf_forecaster = SFForecaster()

def train_sf_model(data):
    """
    Train the SF model with uploaded data
    """
    try:
        metrics = sf_forecaster.fit(data)
        return {
            'success': True,
            'metrics': metrics,
            'message': 'SF model trained successfully with Ridge Regression'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'message': 'Failed to train SF model'
        }

def sf_forecast(category_name, months_ahead=1):
    """
    Generate forecast using SF pipeline
    """
    try:
        if not sf_forecaster.is_trained:
            return {
                'success': False,
                'error': 'Model not trained',
                'message': 'Please train the model first by uploading data'
            }
        
        predictions = sf_forecaster.predict_category(category_name, months_ahead)
        insights = sf_forecaster.get_category_insights(category_name)
        
        return {
            'success': True,
            'predictions': predictions,
            'insights': insights,
            'model': 'Ridge Regression',
            'pipeline': 'SF'
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'message': f'Failed to generate forecast for {category_name}'
        }