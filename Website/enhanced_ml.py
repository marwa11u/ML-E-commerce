"""
Optimized ML System for E-commerce Sales Forecasting
- Single best-performing model (Lasso) for speed
- Streamlined feature engineering
- Fast predictions with minimal overhead
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, ExtraTreesRegressor
from sklearn.linear_model import Ridge, Lasso, ElasticNet
from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
import xgboost as xgb
import lightgbm as lgb
from scipy import stats
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class AdvancedFeatureEngineer:
    """Advanced feature engineering for time series forecasting"""
    
    def __init__(self):
        self.scaler = RobustScaler()
        
    def create_time_features(self, df):
        """Create comprehensive time-based features"""
        df = df.copy()
        
        # Basic time features
        df['Year'] = df['Order_Date'].dt.year
        df['Month'] = df['Order_Date'].dt.month
        df['Quarter'] = df['Order_Date'].dt.quarter
        df['DayOfYear'] = df['Order_Date'].dt.dayofyear
        df['WeekOfYear'] = df['Order_Date'].dt.isocalendar().week
        
        # Cyclical encoding (crucial for seasonality)
        df['Month_sin'] = np.sin(2 * np.pi * df['Month'] / 12)
        df['Month_cos'] = np.cos(2 * np.pi * df['Month'] / 12)
        df['Quarter_sin'] = np.sin(2 * np.pi * df['Quarter'] / 4)
        df['Quarter_cos'] = np.cos(2 * np.pi * df['Quarter'] / 4)
        df['DayOfYear_sin'] = np.sin(2 * np.pi * df['DayOfYear'] / 365)
        df['DayOfYear_cos'] = np.cos(2 * np.pi * df['DayOfYear'] / 365)
        
        return df
    
    def create_lag_features(self, df, target_col='Revenue', max_lags=24):
        """Create lagged features with different time horizons"""
        df = df.copy()
        
        # Standard lags
        for lag in [1, 2, 3, 6, 12, 24]:
            if lag <= max_lags:
                df[f'{target_col}_lag{lag}'] = df[target_col].shift(lag)
        
        # Seasonal lags (important for retail)
        seasonal_lags = [12, 24, 36]  # 1, 2, 3 years
        for lag in seasonal_lags:
            if lag <= len(df):
                df[f'{target_col}_seasonal_lag{lag}'] = df[target_col].shift(lag)
        
        return df
    
    def create_rolling_features(self, df, target_col='Revenue'):
        """Create rolling statistics with multiple windows"""
        df = df.copy()
        
        windows = [6, 12]
        stats_funcs = ['mean', 'std']
        
        for window in windows:
            for stat_func in stats_funcs:
                col_name = f'{target_col}_roll{window}_{stat_func}'
                if stat_func == 'std':
                    df[col_name] = df[target_col].rolling(window=window, min_periods=1).std()
                elif stat_func == 'min':
                    df[col_name] = df[target_col].rolling(window=window, min_periods=1).min()
                elif stat_func == 'max':
                    df[col_name] = df[target_col].rolling(window=window, min_periods=1).max()
                elif stat_func == 'median':
                    df[col_name] = df[target_col].rolling(window=window, min_periods=1).median()
                else:  # mean
                    df[col_name] = df[target_col].rolling(window=window, min_periods=1).mean()
        
        return df
    
    def create_trend_features(self, df, target_col='Revenue'):
        """Create trend and momentum indicators"""
        df = df.copy()
        
        # Rate of change
        for period in [1, 3, 6, 12]:
            df[f'{target_col}_roc{period}'] = df[target_col].pct_change(periods=period)
        
        # Momentum indicators
        df[f'{target_col}_momentum3'] = df[target_col] - df[target_col].shift(3)
        df[f'{target_col}_momentum6'] = df[target_col] - df[target_col].shift(6)
        df[f'{target_col}_momentum12'] = df[target_col] - df[target_col].shift(12)
        
        # Simplified trend features (much faster)
        df[f'{target_col}_trend6'] = df[target_col].rolling(6).mean() - df[target_col].rolling(12).mean()
        df[f'{target_col}_trend12'] = df[target_col].rolling(12).mean() - df[target_col].rolling(24).mean()
        
        return df
    
    def create_seasonal_features(self, df):
        """Create advanced seasonal features"""
        df = df.copy()
        
        # Holiday seasons (retail-specific)
        df['Is_Q4'] = df['Month'].isin([10, 11, 12]).astype(int)
        df['Is_Holiday_Season'] = df['Month'].isin([11, 12]).astype(int)
        df['Is_Back_To_School'] = df['Month'].isin([8, 9]).astype(int)
        df['Is_Spring'] = df['Month'].isin([3, 4, 5]).astype(int)
        df['Is_Summer'] = df['Month'].isin([6, 7, 8]).astype(int)
        
        # Month-specific dummies for non-linear relationships
        for month in range(1, 13):
            df[f'Month_{month}'] = (df['Month'] == month).astype(int)
        
        return df
    
    def create_volatility_features(self, df, target_col='Revenue'):
        """Create volatility and stability measures"""
        df = df.copy()
        
        # Essential volatility features only
        rolling_mean = df[target_col].rolling(window=12, min_periods=1).mean()
        rolling_std = df[target_col].rolling(window=12, min_periods=1).std()
        df[f'{target_col}_cv12'] = rolling_std / (rolling_mean + 1e-8)
        
        return df
    
    def apply_all_features(self, df, target_col='Revenue'):
        """Apply all feature engineering techniques"""
        print("🔧 Starting advanced feature engineering...")
        
        # Ensure datetime
        if not pd.api.types.is_datetime64_any_dtype(df['Order_Date']):
            df['Order_Date'] = pd.to_datetime(df['Order_Date'])
            
        df = df.sort_values('Order_Date').reset_index(drop=True)
        
        # Apply all feature engineering
        df = self.create_time_features(df)
        print("✅ Time features created")
        
        df = self.create_lag_features(df, target_col)
        print("✅ Lag features created")
        
        df = self.create_rolling_features(df, target_col)
        print("✅ Rolling features created")
        
        df = self.create_trend_features(df, target_col)
        print("✅ Trend features created")
        
        df = self.create_seasonal_features(df)
        print("✅ Seasonal features created")
        
        df = self.create_volatility_features(df, target_col)
        print("✅ Volatility features created")
        
        print(f"🚀 Feature engineering complete! Created {len(df.columns)} features")
        return df


class FastForecaster:
    """Optimized single-model forecasting system for speed"""
    
    def __init__(self):
        # Use only the best performing model (Lasso based on historical performance)
        self.model = Pipeline([
            ('scaler', StandardScaler()),
            ('model', Lasso(alpha=10, random_state=42))
        ])
        self.feature_engineer = AdvancedFeatureEngineer()
        self.feature_importance = {}
        self.is_fitted = False
        

    
    def _validate_and_clean_data(self, X, y):
        """Clean and validate training data"""
        # Remove infinite values
        X = X.replace([np.inf, -np.inf], np.nan)
        
        # Handle missing values
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        X[numeric_cols] = X[numeric_cols].fillna(X[numeric_cols].median())
        
        # Remove rows where target is NaN
        valid_idx = ~np.isnan(y)
        X = X[valid_idx].reset_index(drop=True)
        y = y[valid_idx]
        
        return X, y
    
    def fit(self, X, y):
        """Train optimized single model for speed"""
        print("🎯 Training optimized forecasting model...")
        
        # Clean data
        X, y = self._validate_and_clean_data(X, y)
        
        if len(X) < 10:
            raise ValueError("Insufficient data for training (need at least 10 samples)")
        
        try:
            # Train the single best model (Lasso)
            self.model.fit(X, y)
            self.is_fitted = True
            print("✅ Model trained successfully!")
            
        except Exception as e:
            raise ValueError(f"Model training failed: {str(e)}")
        
        return self
    
    def predict(self, X):
        """Make fast single model predictions"""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction")
        
        # Clean prediction data
        X = X.replace([np.inf, -np.inf], np.nan)
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        X[numeric_cols] = X[numeric_cols].fillna(X[numeric_cols].median())
        
        try:
            return self.model.predict(X)
        except Exception as e:
            raise ValueError(f"Prediction failed: {str(e)}")
    
    def get_feature_importance(self, top_n=20):
        """Get top important features from Lasso coefficients"""
        if not self.is_fitted:
            return {}
        
        try:
            # Get Lasso coefficients (absolute values indicate importance)
            lasso_model = self.model.named_steps['model']
            coefficients = np.abs(lasso_model.coef_)
            
            # Create a simple feature importance dict
            # Note: We don't have feature names here, so we'll use indices
            importance_dict = {f'feature_{i}': coef for i, coef in enumerate(coefficients)}
            
            # Sort by importance
            sorted_features = sorted(
                importance_dict.items(), 
                key=lambda x: x[1], 
                reverse=True
            )
            
            return dict(sorted_features[:top_n])
        except:
            return {}


def create_enhanced_pipeline(data, product_name):
    """Create enhanced product pipeline with advanced features"""
    # Filter data for specific product
    product_data = data[data['Product_Category'] == product_name].copy()
    
    if len(product_data) == 0:
        return None
    
    # Group by month
    monthly_data = product_data.groupby(
        product_data['Order_Date'].dt.to_period('M')
    ).agg({
        'Revenue': ['sum', 'mean', 'std', 'count'],
        'Quantity': ['sum', 'mean'],
        'Product_Price': ['mean', 'std']
    }).reset_index()
    
    # Flatten column names
    monthly_data.columns = [
        'Order_Date',
        'Revenue', 'Revenue_mean_per_order', 'Revenue_std', 'Order_count',
        'Quantity', 'Quantity_mean_per_order',
        'Product_Price', 'Product_Price_std'
    ]
    
    monthly_data['Order_Date'] = monthly_data['Order_Date'].dt.to_timestamp()
    monthly_data = monthly_data.sort_values('Order_Date').reset_index(drop=True)
    
    # Fill missing values
    monthly_data = monthly_data.fillna(method='ffill').fillna(method='bfill')
    
    # Apply advanced feature engineering
    feature_engineer = AdvancedFeatureEngineer()
    enhanced_data = feature_engineer.apply_all_features(monthly_data, 'Revenue')
    
    return enhanced_data


def enhanced_forecast(data, product_name, months_ahead=1):
    """Enhanced forecasting with ensemble approach"""
    print(f"🎯 Starting enhanced forecast for {product_name}")
    
    # Create enhanced pipeline
    product_monthly = create_enhanced_pipeline(data, product_name)
    
    if product_monthly is None or len(product_monthly) == 0:
        raise ValueError(f"No data found for product {product_name}")
    
    if len(product_monthly) < 12:
        raise ValueError(f"Insufficient data for {product_name} (need at least 12 months)")
    
    # Prepare features (exclude target and date columns)
    exclude_cols = ['Order_Date', 'Revenue']
    feature_cols = [col for col in product_monthly.columns if col not in exclude_cols]
    
    # Clean data
    clean_data = product_monthly.dropna(subset=['Revenue'])
    
    if len(clean_data) < 6:
        raise ValueError(f"Insufficient clean data for {product_name}")
    
    # Prepare training data
    X = clean_data[feature_cols].copy()
    y = clean_data['Revenue'].values
    
    # Train ensemble model
    ensemble = FastForecaster()
    ensemble.fit(X, y)
    
    # Make prediction (use last row as base for prediction)
    last_row = X.iloc[-1:].copy()
    
    # Generate prediction
    prediction = ensemble.predict(last_row)[0]
    
    # Calculate confidence metrics
    recent_actual = y[-6:]  # Last 6 months
    recent_mean = np.mean(recent_actual)
    recent_std = np.std(recent_actual)
    
    # Confidence based on model performance and data stability
    confidence = min(90, max(60, 85 - (recent_std / recent_mean) * 100))
    
    # Determine trend
    if len(y) >= 3:
        recent_trend = np.mean(y[-3:]) - np.mean(y[-6:-3]) if len(y) >= 6 else y[-1] - y[-2]
        trend = 'up' if recent_trend > recent_mean * 0.05 else 'down' if recent_trend < -recent_mean * 0.05 else 'stable'
    else:
        trend = 'stable'
    
    # Get feature importance
    top_features = ensemble.get_feature_importance(top_n=10)
    
    # Calculate additional metrics
    current_period_data = {
        'avgMonthlyRevenue': float(recent_mean),
        'avgMonthlyUnits': float(clean_data['Quantity'].iloc[-6:].mean()),
        'avgPricePerUnit': float(clean_data['Product_Price'].iloc[-6:].mean())
    }
    
    return {
        'productName': product_name,
        'currentPeriod': current_period_data,
        'forecast': {
            'predictedRevenue': float(max(0, prediction)),
            'predictedUnits': float(max(1, prediction / current_period_data['avgPricePerUnit'])),
            'predictedPrice': float(current_period_data['avgPricePerUnit']),
            'confidence': float(confidence),
            'trend': trend
        },
        'modelInfo': {
            'modelType': 'Lasso Regression',
            'topFeatures': top_features,
            'dataPoints': len(clean_data)
        }
    }
