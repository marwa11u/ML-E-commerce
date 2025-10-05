"""
Real Explainable AI for Sales Forecasting
Analyzes actual patterns, seasonality, trends, and provides reasoning for predictions
Enhanced with Groq API for natural language generation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
import os
from dotenv import load_dotenv
from groq import Groq
import json

# Load environment variables
load_dotenv()

# Initialize Groq client
try:
    groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))
    GROQ_AVAILABLE = True
    print("🚀 Groq API client initialized successfully!")
except Exception as e:
    print(f"⚠️ Groq API not available: {e}")
    groq_client = None
    GROQ_AVAILABLE = False

class ExplainableAI:
    """Real explainable AI that analyzes why sales will behave in a certain way"""
    
    def __init__(self):
        self.patterns = {}
        self.seasonal_analysis = {}
        self.trend_analysis = {}
        self.explanations = []
    
    def analyze_seasonality(self, monthly_data, product_name):
        """Analyze seasonal patterns and their impact"""
        print(f"🔍 Analyzing seasonality for {product_name}")
        
        # Debug: Show the data being analyzed
        print(f"📊 Seasonal analysis using {len(monthly_data)} months of data")
        print(f"💰 Revenue data range: ${monthly_data['Revenue'].min():,.0f} - ${monthly_data['Revenue'].max():,.0f}")
        
        # Group by month to find seasonal patterns
        monthly_avg = monthly_data.groupby(monthly_data['Order_Date'].dt.month)['Revenue'].mean()
        overall_avg = monthly_data['Revenue'].mean()
        
        print(f"📈 Overall monthly average: ${overall_avg:,.0f}")
        
        seasonal_patterns = []
        strongest_months = []
        weakest_months = []
        
        for month, avg_revenue in monthly_avg.items():
            month_name = datetime(2023, month, 1).strftime('%B')
            impact = (avg_revenue - overall_avg) / overall_avg * 100
            
            if impact > 20:
                strongest_months.append((month_name, impact))
                seasonal_patterns.append(f"{month_name} shows +{impact:.0f}% above average")
            elif impact < -20:
                weakest_months.append((month_name, impact))
                seasonal_patterns.append(f"{month_name} shows {impact:.0f}% below average")
        
        # Analyze upcoming month seasonality
        next_month = (datetime.now().month % 12) + 1
        next_month_name = datetime(2023, next_month, 1).strftime('%B')
        
        if next_month in monthly_avg.index:
            next_month_impact = (monthly_avg[next_month] - overall_avg) / overall_avg * 100
            
            if abs(next_month_impact) > 10:
                seasonal_impact = f"The forecast for next month ({next_month_name}) is influenced by seasonal patterns - historically, {next_month_name} performs {next_month_impact:+.0f}% compared to the yearly average."
            else:
                seasonal_impact = f"Next month ({next_month_name}) typically shows stable seasonal performance, close to yearly average."
        else:
            seasonal_impact = "Seasonal impact for next month is minimal based on available data."
            
        return {
            'seasonal_impact': seasonal_impact,
            'strongest_months': strongest_months,
            'weakest_months': weakest_months,
            'seasonal_strength': 'High' if len(strongest_months + weakest_months) > 3 else 'Moderate' if len(strongest_months + weakest_months) > 1 else 'Low'
        }
    
    def analyze_trends(self, monthly_data, product_name):
        """Analyze trend patterns and momentum"""
        print(f"📈 Analyzing trends for {product_name}")
        
        # Debug: Show trend analysis data
        print(f"📊 Trend analysis using {len(monthly_data)} months of data")
        if len(monthly_data) >= 6:
            recent_6m_data = monthly_data.tail(6)
            print(f"💰 Recent 6 months avg: ${recent_6m_data['Revenue'].mean():,.0f}")
            print(f"📅 Recent period: {recent_6m_data['Order_Date'].min().strftime('%Y-%m')} to {recent_6m_data['Order_Date'].max().strftime('%Y-%m')}")
        
        # Recent trend (last 6 months vs previous 6 months)
        recent_6m = monthly_data.tail(6)['Revenue'].mean()
        previous_6m = monthly_data.iloc[-12:-6]['Revenue'].mean() if len(monthly_data) >= 12 else monthly_data.iloc[:-6]['Revenue'].mean()
        
        trend_change = (recent_6m - previous_6m) / previous_6m * 100 if previous_6m > 0 else 0
        
        # Long-term trend (entire period)
        if len(monthly_data) >= 12:
            # Calculate trend slope
            x = np.arange(len(monthly_data))
            y = monthly_data['Revenue'].values
            trend_slope = np.polyfit(x, y, 1)[0]
            
            # Trend strength
            correlation = np.corrcoef(x, y)[0, 1]
            trend_strength = abs(correlation)
        else:
            trend_slope = 0
            trend_strength = 0
        
        # Momentum analysis
        last_3m = monthly_data.tail(3)['Revenue'].mean()
        prev_3m = monthly_data.iloc[-6:-3]['Revenue'].mean() if len(monthly_data) >= 6 else monthly_data.iloc[:-3]['Revenue'].mean()
        momentum = (last_3m - prev_3m) / prev_3m * 100 if prev_3m > 0 else 0
        
        # Generate trend explanation
        if trend_change > 15:
            trend_explanation = f"Sales are showing strong upward momentum with recent 6-month performance {trend_change:+.0f}% higher than the previous period. This positive trend is likely to continue into next month."
        elif trend_change > 5:
            trend_explanation = f"Sales show moderate growth with {trend_change:+.0f}% improvement in recent months, suggesting stable growth trajectory."
        elif trend_change < -15:
            trend_explanation = f"Sales have declined {trend_change:.0f}% in recent months compared to the previous period, indicating a concerning downward trend that may impact next month's performance."
        elif trend_change < -5:
            trend_explanation = f"Sales show a slight decline of {trend_change:.0f}% in recent performance, suggesting some caution for future projections."
        else:
            trend_explanation = "Sales performance has been relatively stable with minimal trend changes, indicating predictable demand patterns."
        
        return {
            'trend_explanation': trend_explanation,
            'trend_direction': 'up' if trend_change > 5 else 'down' if trend_change < -5 else 'stable',
            'trend_strength': trend_strength,
            'momentum': momentum,
            'recent_performance': trend_change
        }
    
    def analyze_volatility_patterns(self, monthly_data, product_name):
        """Analyze volatility and demand patterns"""
        print(f"📊 Analyzing volatility patterns for {product_name}")
        
        # Calculate coefficient of variation
        cv = monthly_data['Revenue'].std() / monthly_data['Revenue'].mean()
        
        # Recent volatility vs historical
        recent_cv = monthly_data.tail(6)['Revenue'].std() / monthly_data.tail(6)['Revenue'].mean()
        historical_cv = monthly_data.iloc[:-6]['Revenue'].std() / monthly_data.iloc[:-6]['Revenue'].mean() if len(monthly_data) > 6 else cv
        
        # Identify outliers and their patterns
        Q1 = monthly_data['Revenue'].quantile(0.25)
        Q3 = monthly_data['Revenue'].quantile(0.75)
        IQR = Q3 - Q1
        outliers = monthly_data[(monthly_data['Revenue'] < Q1 - 1.5*IQR) | (monthly_data['Revenue'] > Q3 + 1.5*IQR)]
        
        # Generate volatility explanation
        if cv > 0.5:
            volatility_explanation = f"Sales show high volatility (CV: {cv:.1%}), with significant month-to-month variations. This makes predictions less certain but also indicates potential for high-growth months."
        elif cv > 0.3:
            volatility_explanation = f"Sales demonstrate moderate volatility (CV: {cv:.1%}), showing some predictable patterns while maintaining growth potential."
        else:
            volatility_explanation = f"Sales are relatively stable (CV: {cv:.1%}), indicating consistent demand patterns and more reliable forecasting."
        
        # Recent stability analysis
        if recent_cv < historical_cv * 0.8:
            stability_trend = "Recent months show improved stability compared to historical patterns, increasing forecast confidence."
        elif recent_cv > historical_cv * 1.2:
            stability_trend = "Recent months show increased volatility, suggesting changing market conditions that add uncertainty to predictions."
        else:
            stability_trend = "Volatility patterns remain consistent with historical behavior."
        
        return {
            'volatility_explanation': volatility_explanation,
            'stability_trend': stability_trend,
            'coefficient_variation': cv,
            'outlier_count': len(outliers),
            'predictability': 'High' if cv < 0.2 else 'Medium' if cv < 0.4 else 'Low'
        }
    
    def analyze_historical_patterns(self, monthly_data, product_name):
        """Analyze historical performance patterns"""
        print(f"🕒 Analyzing historical patterns for {product_name}")
        
        # Year-over-year growth (if data spans multiple years)
        monthly_data['Year'] = monthly_data['Order_Date'].dt.year
        monthly_data['Month'] = monthly_data['Order_Date'].dt.month
        
        yoy_patterns = []
        if len(monthly_data['Year'].unique()) > 1:
            for year in sorted(monthly_data['Year'].unique())[1:]:
                current_year_avg = monthly_data[monthly_data['Year'] == year]['Revenue'].mean()
                prev_year_avg = monthly_data[monthly_data['Year'] == year-1]['Revenue'].mean()
                
                if prev_year_avg > 0:
                    yoy_growth = (current_year_avg - prev_year_avg) / prev_year_avg * 100
                    yoy_patterns.append(f"{year}: {yoy_growth:+.0f}% vs {year-1}")
        
        # Best and worst performing periods
        best_month = monthly_data.loc[monthly_data['Revenue'].idxmax()]
        worst_month = monthly_data.loc[monthly_data['Revenue'].idxmin()]
        
        best_performance = f"Peak performance: {best_month['Order_Date'].strftime('%B %Y')} (${best_month['Revenue']:,.0f})"
        worst_performance = f"Lowest performance: {worst_month['Order_Date'].strftime('%B %Y')} (${worst_month['Revenue']:,.0f})"
        
        # Recent vs historical average
        recent_avg = monthly_data.tail(3)['Revenue'].mean()
        historical_avg = monthly_data['Revenue'].mean()
        performance_vs_history = (recent_avg - historical_avg) / historical_avg * 100
        
        historical_context = f"Current performance is {performance_vs_history:+.0f}% compared to the historical average of ${historical_avg:,.0f}/month."
        
        return {
            'yoy_patterns': yoy_patterns,
            'best_performance': best_performance,
            'worst_performance': worst_performance,
            'historical_context': historical_context,
            'data_span_months': len(monthly_data)
        }
    
    def generate_forecast_reasoning(self, monthly_data, product_name, predicted_revenue, confidence):
        """Generate comprehensive reasoning for the forecast"""
        print(f"🧠 Generating forecast reasoning for {product_name}")
        
        # Analyze all patterns
        seasonal = self.analyze_seasonality(monthly_data, product_name)
        trends = self.analyze_trends(monthly_data, product_name)
        volatility = self.analyze_volatility_patterns(monthly_data, product_name)
        historical = self.analyze_historical_patterns(monthly_data, product_name)
        
        # Current month context
        current_avg = monthly_data.tail(3)['Revenue'].mean()
        prediction_change = (predicted_revenue - current_avg) / current_avg * 100
        
        # Generate comprehensive explanation
        explanations = []
        
        # Main prediction reasoning
        if prediction_change > 10:
            main_reason = f"The model predicts a ${predicted_revenue:,.0f} revenue for next month ({prediction_change:+.0f}% increase), driven by:"
        elif prediction_change < -10:
            main_reason = f"The model predicts a ${predicted_revenue:,.0f} revenue for next month ({prediction_change:.0f}% decrease), influenced by:"
        else:
            main_reason = f"The model predicts stable revenue of ${predicted_revenue:,.0f} for next month ({prediction_change:+.0f}% change), based on:"
        
        explanations.append(main_reason)
        
        # Add seasonal reasoning
        explanations.append(f"🌊 **Seasonal Impact**: {seasonal['seasonal_impact']}")
        
        # Add trend reasoning
        explanations.append(f"📈 **Trend Analysis**: {trends['trend_explanation']}")
        
        # Add volatility reasoning
        explanations.append(f"📊 **Market Stability**: {volatility['volatility_explanation']} {volatility['stability_trend']}")
        
        # Add historical context
        explanations.append(f"🕒 **Historical Context**: {historical['historical_context']}")
        
        # Add confidence reasoning
        confidence_factors = []
        if seasonal['seasonal_strength'] == 'High':
            confidence_factors.append("strong seasonal patterns")
        if trends['trend_strength'] > 0.7:
            confidence_factors.append("clear trend direction")
        if volatility['predictability'] == 'High':
            confidence_factors.append("low volatility")
        if historical['data_span_months'] > 24:
            confidence_factors.append("extensive historical data")
        
        if confidence_factors:
            confidence_explanation = f"🎯 **Confidence Level ({confidence:.0f}%)**: Based on {', '.join(confidence_factors[:2])}" + (f" and {len(confidence_factors)-2} other factors" if len(confidence_factors) > 2 else "")
        else:
            confidence_explanation = f"🎯 **Confidence Level ({confidence:.0f}%)**: Moderate confidence due to limited historical patterns and data variability"
        
        explanations.append(confidence_explanation)
        
        # Try to generate Groq-enhanced explanation
        groq_enhanced = None
        if GROQ_AVAILABLE:
            try:
                groq_enhanced = self.generate_groq_explanation(
                    seasonal, trends, volatility, historical, 
                    product_name, predicted_revenue, confidence, prediction_change
                )
            except Exception as e:
                print(f"⚠️ Groq enhancement failed: {e}")
        
        # Enhance original analysis with Groq if available
        enhanced_seasonal = seasonal.copy()
        enhanced_trends = trends.copy()
        enhanced_volatility = volatility.copy()
        enhanced_historical = historical.copy()
        
        if groq_enhanced:
            # Merge Groq enhancements into existing analysis
            if 'seasonal_analysis' in groq_enhanced:
                enhanced_seasonal.update(groq_enhanced['seasonal_analysis'])
            if 'trend_analysis' in groq_enhanced:
                enhanced_trends.update(groq_enhanced['trend_analysis'])
            if 'volatility_analysis' in groq_enhanced:
                enhanced_volatility.update(groq_enhanced['volatility_analysis'])
            if 'historical_analysis' in groq_enhanced:
                enhanced_historical.update(groq_enhanced['historical_analysis'])
        
        # Extract strategic recommendations from Groq response (flexible key matching)
        strategic_recommendations = None
        if groq_enhanced:
            for key in ['strategic_recommendations', 'business_recommendations']:
                if key in groq_enhanced:
                    strategic_recommendations = groq_enhanced[key]
                    break
        
        return {
            'main_explanation': explanations,
            'seasonal_analysis': enhanced_seasonal,
            'trend_analysis': enhanced_trends,
            'volatility_analysis': enhanced_volatility,
            'historical_analysis': enhanced_historical,
            'strategic_recommendations': strategic_recommendations,
            'groq_enhanced': groq_enhanced,
            'prediction_factors': {
                'seasonal_impact': abs(prediction_change * 0.3) if seasonal['seasonal_strength'] != 'Low' else 0,
                'trend_impact': abs(trends['recent_performance'] * 0.4),
                'momentum_impact': abs(trends['momentum'] * 0.2),
                'stability_factor': 100 - (volatility['coefficient_variation'] * 100)
            }
        }
    
    def generate_groq_explanation(self, seasonal, trends, volatility, historical, product_name, predicted_revenue, confidence, prediction_change):
        """Generate enhanced explanation using Groq API"""
        
        # Prepare context for Groq
        analysis_summary = {
            'product': product_name,
            'predicted_revenue': f"${predicted_revenue:,.0f}",
            'growth_rate': f"{prediction_change:+.1f}%",
            'confidence': f"{confidence:.0f}%",
            'seasonal_strength': seasonal['seasonal_strength'],
            'trend_direction': trends['trend_direction'],
            'trend_momentum': f"{trends['momentum']:+.1f}%",
            'volatility_level': volatility['predictability'],
            'data_span': f"{historical['data_span_months']} months"
        }
        
        # Create prompt for Groq
        prompt = f"""You are an expert business analyst explaining sales forecasts to executives. Based on comprehensive data analysis, provide a clear, engaging explanation.

FORECAST DATA:
- Product: {analysis_summary['product']}
- Predicted Revenue: {analysis_summary['predicted_revenue']} 
- Growth vs Current: {analysis_summary['growth_rate']}
- Model Confidence: {analysis_summary['confidence']}

ANALYSIS INSIGHTS:
- Seasonal Patterns: {seasonal['seasonal_strength']} strength
  {f"- Peak months: {', '.join([month for month, _ in seasonal['strongest_months'][:2]])}" if seasonal['strongest_months'] else ""}
  {f"- Weak months: {', '.join([month for month, _ in seasonal['weakest_months'][:2]])}" if seasonal['weakest_months'] else ""}

- Market Trends: {trends['trend_direction']} trend with {analysis_summary['trend_momentum']} momentum
  - Recent performance: {trends['trend_explanation']}

- Market Stability: {volatility['predictability']} predictability
  - {volatility['volatility_explanation']}
  - {volatility['stability_trend']}

- Historical Context: {analysis_summary['data_span']} of historical data
  - {historical['historical_context']}

TASK: Create SIMPLE, CLEAR analysis sections. Use plain business language, not technical jargon. Keep explanations detailed and actionable for the main analysis, but make strategic recommendations concise:

{{
  "seasonal_analysis": {{
    "seasonal_impact": "Sales peak in **{', '.join([month for month, _ in seasonal['strongest_months'][:2]])})** with **{prediction_change:+.0f}%** seasonal boost. Focus marketing during these months.",
    "seasonal_strength": "{seasonal['seasonal_strength']}",
    "peak_months": ["{', '.join([month for month, _ in seasonal['strongest_months'][:3]])}"],
    "additional_insights": "Plan inventory and staffing for peak season demand."
  }},
  "trend_analysis": {{
    "trend_explanation": "Sales are **{trends['trend_direction']}** with **{analysis_summary['trend_momentum']}** growth momentum. Trend looks sustainable for next month.",
    "trend_direction": "{trends['trend_direction']}", 
    "momentum": "{analysis_summary['trend_momentum']}",
    "trend_insights": "Keep current strategy - it's working well."
  }},
  "volatility_analysis": {{
    "volatility_explanation": "Sales vary month-to-month (**{volatility['predictability'].lower()}** predictability). Expect some ups and downs.",
    "stability_trend": "Recent months show better stability. Forecasts are more reliable now.",
    "predictability": "{volatility['predictability']}",
    "risk_insight": "Keep flexible inventory to handle sales swings."
  }},
  "historical_analysis": {{
    "historical_context": "Current sales are **{(prediction_change if prediction_change > 0 else 0):+.0f}% higher** than historical average. Strong performance continues.",
    "data_span_months": {historical['data_span_months']},
    "yoy_patterns": {historical['yoy_patterns'] if historical['yoy_patterns'] else ['No multi-year data available']},
    "performance_trend": "Sales trajectory looks positive based on past performance."
  }},
  "strategic_recommendations": {{
    "pricing_strategy": "Brief, actionable pricing recommendation (max 12 words)",
    "marketing_focus": "Brief, actionable marketing strategy (max 12 words)",
    "inventory_planning": "Brief, actionable inventory advice (max 12 words)", 
    "risk_management": "Brief, actionable risk approach (max 12 words)"
  }}
}}

Keep it simple, direct, and business-focused. No complex technical terms."""

        try:
            print(f"🔄 Calling Groq API for {product_name}...")
            
            # Call Groq API
            response = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",  # Higher quality model
                messages=[
                    {"role": "system", "content": "You are an expert business analyst who creates clear, actionable explanations of sales forecasts for executive audiences. Always respond with valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent, factual responses
                max_tokens=1000,
                response_format={"type": "json_object"}
            )
            
            print(f"📨 Groq API response received for {product_name}")
            
            # Parse the response
            groq_explanation = json.loads(response.choices[0].message.content)
            
            print(f"✅ Groq enhancement generated successfully for {product_name}")
            print(f"📊 Response keys: {list(groq_explanation.keys())}")
            
            return groq_explanation
            
        except Exception as e:
            print(f"❌ Groq API call failed for {product_name}: {e}")
            print(f"🔍 Error type: {type(e).__name__}")
            return None


def generate_explainable_forecast(data, product_name, predicted_revenue, confidence):
    """Generate explainable AI analysis for the forecast"""
    
    # Get monthly data for the product
    product_data = data[data['Product_Category'] == product_name].copy()
    
    # Debug: Check product data
    print(f"🔍 Product data for {product_name}: {len(product_data)} records found")
    if len(product_data) == 0:
        print(f"⚠️ No data found for product '{product_name}'. Available products: {data['Product_Category'].unique()[:10]}")
        return {
            'main_explanation': [f"No historical data available for {product_name}"],
            'error': True
        }
    
    # Debug: Show date range
    print(f"📅 Date range for {product_name}: {product_data['Order_Date'].min()} to {product_data['Order_Date'].max()}")
    print(f"💰 Revenue range: ${product_data['Revenue'].min():,.0f} to ${product_data['Revenue'].max():,.0f}")
    
    monthly_data = product_data.groupby(
        product_data['Order_Date'].dt.to_period('M')
    ).agg({
        'Revenue': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    
    monthly_data['Order_Date'] = monthly_data['Order_Date'].dt.to_timestamp()
    monthly_data = monthly_data.sort_values('Order_Date').reset_index(drop=True)
    
    print(f"📊 Monthly aggregated data: {len(monthly_data)} months of data")
    
    # Create explainable AI analyzer
    explainer = ExplainableAI()
    
    # Generate comprehensive reasoning
    reasoning = explainer.generate_forecast_reasoning(
        monthly_data, product_name, predicted_revenue, confidence
    )
    
    return reasoning