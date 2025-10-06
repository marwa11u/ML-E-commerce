#!/usr/bin/env python3
"""
Check all available products in the dataset
"""

import pandas as pd
import sys
import os
import numpy as np
from datetime import datetime

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.join(current_dir, '..', 'Sales Forecast')
sys.path.append(parent_dir)

# Import preprocessing function
from api_server import preprocess_uploaded_data

def main():
    try:
        # Load the data.csv from Sales Forecast folder
        sf_data_path = os.path.join('..', 'Sales Forecast', 'data.csv')
        
        if not os.path.exists(sf_data_path):
            print(f"❌ Data file not found at: {sf_data_path}")
            return
        
        print(f"📂 Loading data from: {sf_data_path}")
        df = pd.read_csv(sf_data_path)
        print(f"📊 Raw data loaded: {len(df)} rows, {len(df.columns)} columns")
        
        # Map columns to expected format
        column_mapping = {}
        if 'Order Date' in df.columns:
            column_mapping['Order_Date'] = 'Order Date'
        if 'Sub-Category' in df.columns:
            column_mapping['Product_Category'] = 'Sub-Category'
        if 'Sales' in df.columns:
            column_mapping['Revenue'] = 'Sales'
        
        # Rename columns to standard format
        df = df.rename(columns={v: k for k, v in column_mapping.items()})
        
        # Parse dates
        df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')
        
        # Apply preprocessing pipeline
        print("🔄 Applying preprocessing pipeline...")
        processed_df = preprocess_uploaded_data(df)
        
        # Get all unique products
        products = sorted(processed_df['Product_Category'].unique())
        total_products = len(products)
        
        print(f"\n✅ Preprocessing complete!")
        print(f"📈 Total products found: {total_products}")
        print(f"📅 Date range: {processed_df['Order_Date'].min()} to {processed_df['Order_Date'].max()}")
        print(f"📊 Total processed records: {len(processed_df)}")
        
        print(f"\n🏷️ All {total_products} available products:")
        print("=" * 80)
        
        for i, product in enumerate(products, 1):
            product_data = processed_df[processed_df['Product_Category'] == product]
            record_count = len(product_data)
            
            # Calculate monthly data
            monthly_data = product_data.groupby(product_data['Order_Date'].dt.to_period('M')).agg({
                'Revenue': 'sum',
                'Quantity': 'sum'
            })
            
            avg_monthly_revenue = monthly_data['Revenue'].mean()
            total_months = len(monthly_data)
            
            print(f"{i:2d}. {product:<25} | {record_count:4d} records | {total_months:2d} months | ${avg_monthly_revenue:8.0f}/month")
        
        print("=" * 80)
        print(f"📋 Ready to test all {total_products} products for consistency!")
        
        return products
        
    except Exception as e:
        print(f"❌ Error checking products: {e}")
        import traceback
        traceback.print_exc()
        return []

if __name__ == "__main__":
    main()