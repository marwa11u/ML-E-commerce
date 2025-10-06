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
        
        # Generate consistent seasonal impact using strongest months (same as groq_enhanced)
        if len(strongest_months) >= 2:
            top_month_names = [month for month, _ in strongest_months[:2]]
            top_month_impacts = [impact for _, impact in strongest_months[:2]]
            avg_impact = sum(top_month_impacts) / len(top_month_impacts)
            
            if avg_impact > 20:
                seasonal_impact = f"Sales peak in {', '.join(top_month_names)} with significant seasonal boost. Focus marketing during these high-demand periods."
            elif avg_impact > 10:
                seasonal_impact = f"Sales are stronger in {', '.join(top_month_names)} ({avg_impact:+.0f}% above average). Plan inventory and staffing accordingly."
            elif avg_impact < -20:
                seasonal_impact = f"Sales decline in weaker months. Peak seasons in {', '.join(top_month_names)} are critical for performance."
            else:
                seasonal_impact = f"Sales show seasonal patterns with peaks in {', '.join(top_month_names)}. Plan marketing accordingly."
        else:
            seasonal_impact = "Seasonal patterns show minimal impact on sales forecasting."
            
        return {
            'seasonal_impact': seasonal_impact,
            'strongest_months': strongest_months,
            'weakest_months': weakest_months,
            'seasonal_strength': 'High' if len(strongest_months + weakest_months) > 3 else 'Moderate' if len(strongest_months + weakest_months) > 1 else 'Low'
        }
    
    def analyze_trends(self, monthly_data, product_name, predicted_revenue=None, current_revenue=None):
        """Analyze trend patterns and momentum - FIXED for consistency"""
        print(f"📈 Analyzing trends for {product_name}")
        
        # Debug: Show trend analysis data
        print(f"📊 Trend analysis using {len(monthly_data)} months of data")
        if len(monthly_data) >= 6:
            recent_6m_data = monthly_data.tail(6)
            print(f"💰 Recent 6 months avg: ${recent_6m_data['Revenue'].mean():,.0f}")
            print(f"📅 Recent period: {recent_6m_data['Order_Date'].min().strftime('%Y-%m')} to {recent_6m_data['Order_Date'].max().strftime('%Y-%m')}")
        
        # Use actual current revenue if provided, otherwise calculate from data
        if current_revenue is None:
            current_revenue = monthly_data.tail(3)['Revenue'].mean()  # Last 3 months average
        
        # Calculate forecast growth rate (if predicted revenue provided)
        forecast_growth = 0
        if predicted_revenue and current_revenue > 0:
            forecast_growth = ((predicted_revenue - current_revenue) / current_revenue * 100)
            print(f"🎯 Forecast growth: {forecast_growth:+.1f}% (${predicted_revenue:,.0f} vs ${current_revenue:,.0f})")
        
        # Historical trend analysis (last 6 months vs previous 6 months)
        recent_6m = monthly_data.tail(6)['Revenue'].mean()
        previous_6m = monthly_data.iloc[-12:-6]['Revenue'].mean() if len(monthly_data) >= 12 else monthly_data.iloc[:-6]['Revenue'].mean()
        
        historical_trend_change = (recent_6m - previous_6m) / previous_6m * 100 if previous_6m > 0 else 0
        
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
        
        # Momentum analysis (consistent with forecast)
        last_3m = monthly_data.tail(3)['Revenue'].mean()
        prev_3m = monthly_data.iloc[-6:-3]['Revenue'].mean() if len(monthly_data) >= 6 else monthly_data.iloc[:-3]['Revenue'].mean()
        momentum = (last_3m - prev_3m) / prev_3m * 100 if prev_3m > 0 else 0
        
        # Use forecast growth if available, otherwise use historical trend
        primary_trend_indicator = forecast_growth if predicted_revenue else historical_trend_change
        
        # Generate consistent trend explanation based on the actual forecast
        if primary_trend_indicator > 15:
            trend_explanation = f"Strong growth momentum with {primary_trend_indicator:+.1f}% expected improvement. This positive trend is supported by recent performance data."
        elif primary_trend_indicator > 5:
            trend_explanation = f"Moderate growth trajectory showing {primary_trend_indicator:+.1f}% improvement, indicating stable demand expansion."
        elif primary_trend_indicator < -15:
            trend_explanation = f"Declining trend with {primary_trend_indicator:.1f}% decrease expected, requiring attention to reverse the downward momentum."
        elif primary_trend_indicator < -5:
            trend_explanation = f"Slight decline of {primary_trend_indicator:.1f}% suggests caution, though the trend may stabilize."
        else:
            trend_explanation = f"Stable performance with {primary_trend_indicator:+.1f}% change, indicating consistent demand patterns."
        
        return {
            'trend_explanation': trend_explanation,
            'trend_direction': 'up' if primary_trend_indicator > 5 else 'down' if primary_trend_indicator < -5 else 'stable',
            'trend_strength': trend_strength,
            'momentum': momentum,
            'recent_performance': historical_trend_change,
            'forecast_growth': forecast_growth,
            'primary_indicator': primary_trend_indicator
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
        
        # Generate volatility explanation aligned with business context
        if cv > 0.5:
            volatility_explanation = f"Sales vary significantly from month to month (CV: {cv:.1%}). Be prepared for fluctuations."
        elif cv > 0.3:
            volatility_explanation = f"Sales show moderate variability (CV: {cv:.1%}), indicating some predictable patterns with occasional swings."
        else:
            volatility_explanation = f"Sales are relatively stable (CV: {cv:.1%}), making forecasts more reliable."
        
        # Recent stability analysis
        if recent_cv < historical_cv * 0.8:
            stability_trend = "Recent months show improved stability, making forecasts more reliable."
        elif recent_cv > historical_cv * 1.2:
            stability_trend = "Recent months show increased volatility, adding some uncertainty to predictions."
        else:
            stability_trend = "Maintain flexible inventory to handle sales swings."
        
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
        
        # Recent vs historical average (consistent with other calculations)
        recent_avg = monthly_data.tail(3)['Revenue'].mean()
        historical_avg = monthly_data['Revenue'].mean()
        performance_vs_history = (recent_avg - historical_avg) / historical_avg * 100
        
        if performance_vs_history > 10:
            historical_context = f"Current sales are {performance_vs_history:+.0f}% higher than the historical average. Strong performance continues."
        elif performance_vs_history < -10:
            historical_context = f"Current sales are {performance_vs_history:.0f}% below historical average, suggesting underperformance."
        else:
            historical_context = f"Current sales are {performance_vs_history:+.0f}% compared to historical average, showing stable performance."
        
        historical_context += f" Sales trajectory looks {'positive' if performance_vs_history >= 0 else 'challenging'} based on past performance."
        
        return {
            'yoy_patterns': yoy_patterns,
            'best_performance': best_performance,
            'worst_performance': worst_performance,
            'historical_context': historical_context,
            'data_span_months': len(monthly_data)
        }
    
    def generate_forecast_reasoning(self, monthly_data, product_name, predicted_revenue, confidence, enhanced_current_revenue=None):
        """Generate comprehensive reasoning for the forecast - FIXED for consistency"""
        print(f"🧠 Generating forecast reasoning for {product_name}")
        
        # Use enhanced current revenue if provided, otherwise fall back to 3-month average
        if enhanced_current_revenue is not None:
            current_avg = enhanced_current_revenue
            print(f"📊 Using Enhanced ML current revenue: ${current_avg:,.0f}")
        else:
            current_avg = monthly_data.tail(3)['Revenue'].mean()
            print(f"📊 Using fallback 3-month average: ${current_avg:,.0f}")
            
        prediction_change = (predicted_revenue - current_avg) / current_avg * 100
        
        print(f"📊 Forecast consistency check:")
        print(f"   Current avg: ${current_avg:,.0f}")
        print(f"   Predicted: ${predicted_revenue:,.0f}")
        print(f"   Growth rate: {prediction_change:+.1f}%")
        print(f"   ⚠️ CONSISTENCY FIX: All trend momentum values now use {prediction_change:+.1f}% forecast growth")
        
        # Analyze all patterns with consistent parameters
        seasonal = self.analyze_seasonality(monthly_data, product_name)
        trends = self.analyze_trends(monthly_data, product_name, predicted_revenue, current_avg)
        volatility = self.analyze_volatility_patterns(monthly_data, product_name)
        historical = self.analyze_historical_patterns(monthly_data, product_name)
        
        # Generate comprehensive explanation
        explanations = []
        
        # Main prediction reasoning with consistent growth calculation
        if prediction_change > 10:
            main_reason = f"The model predicts ${predicted_revenue:,.0f} revenue for next month ({prediction_change:+.1f}% increase), driven by:"
        elif prediction_change < -10:
            main_reason = f"The model predicts ${predicted_revenue:,.0f} revenue for next month ({prediction_change:.1f}% decrease), influenced by:"
        else:
            main_reason = f"The model predicts stable revenue of ${predicted_revenue:,.0f} for next month ({prediction_change:+.1f}% change), based on:"
        
        explanations.append(main_reason)
        
        # Add seasonal reasoning
        explanations.append(f"🌊 **Seasonal Impact**: {seasonal['seasonal_impact']}")
        
        # Add trend reasoning
        explanations.append(f"📈 **Trend Analysis**: {trends['trend_explanation']}")
        
        # Add volatility reasoning
        explanations.append(f"📊 **Market Stability**: {volatility['volatility_explanation']} {volatility['stability_trend']}")
        
        # Add forecast-aware historical context
        if prediction_change < -10:
            forecast_aware_context = f"Current sales average ${current_avg:,.0f}, but forecast shows {prediction_change:.1f}% decline. Market conditions suggest challenges ahead."
        elif prediction_change > 10:
            forecast_aware_context = f"Current sales are performing well with {prediction_change:+.1f}% growth expected. Strong performance trajectory continues."
        else:
            forecast_aware_context = f"Current sales are stable with {prediction_change:+.1f}% change expected. Performance remains consistent with historical patterns."
        
        explanations.append(f"🕒 **Historical Context**: {forecast_aware_context}")
        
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
        
        # Create analysis summary with consistent values
        analysis_summary = {
            'product': product_name,
            'predicted_revenue': f"${predicted_revenue:,.0f}",
            'growth_rate': f"{prediction_change:+.1f}%",
            'confidence': f"{confidence:.0f}%",
            'seasonal_strength': seasonal['seasonal_strength'],
            'trend_direction': trends['trend_direction'],
            'trend_momentum': f"{prediction_change:+.1f}%",  # CONSISTENT: Use prediction_change
            'volatility_level': volatility['predictability'],
            'data_span': f"{historical['data_span_months']} months"
        }
        
        # Try to generate Groq-enhanced explanation
        groq_enhanced = None
        if GROQ_AVAILABLE:
            try:
                groq_enhanced = self.generate_groq_explanation(
                    seasonal, trends, volatility, historical, 
                    product_name, predicted_revenue, confidence, prediction_change, analysis_summary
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
            'analysis_summary': analysis_summary,  # FIXED: Include analysis_summary with correct trend_momentum
            'groq_enhanced': groq_enhanced,
            'prediction_factors': {
                'seasonal_impact': abs(prediction_change * 0.3) if seasonal['seasonal_strength'] != 'Low' else 0,
                'trend_impact': abs(trends['recent_performance'] * 0.4),
                'momentum_impact': abs(trends['momentum'] * 0.2),
                'stability_factor': 100 - (volatility['coefficient_variation'] * 100)
            }
        }
    
    def generate_groq_explanation(self, seasonal, trends, volatility, historical, product_name, predicted_revenue, confidence, prediction_change, analysis_summary):
        """Generate enhanced explanation using Groq API"""
        
        # Pre-calculate forecast-aware messages to avoid template complexity
        if prediction_change < -10:
            trend_explanation_text = f"Sales are experiencing a significant decline with a {analysis_summary['trend_momentum']} forecast change. This downward trend requires immediate strategic intervention to reverse the momentum and protect revenue."
            trend_insights_text = "Consider promotional campaigns, pricing adjustments, or product repositioning to address the declining sales trend."
            # Use the same seasonal months as main_explanation for consistency
            strongest_month_names = [month for month, _ in seasonal['strongest_months'][:2]] if seasonal['strongest_months'] else ['peak months']
            seasonal_impact_text = f"Sales peak in {', '.join(strongest_month_names)}, but seasonal factors won't offset the declining trend. Consider targeted promotions during these months."
            historical_context_text = f"Current performance is {prediction_change:.1f}% below forecast expectations, indicating the need for corrective action to improve results."
            performance_trend_text = "Historical patterns suggest market challenges ahead that require proactive management and strategic adjustments."
        elif prediction_change > 10:
            trend_explanation_text = f"Sales are showing strong growth with a {analysis_summary['trend_momentum']} forecast change. This positive momentum appears sustainable and suggests successful market positioning."
            trend_insights_text = "Maintain current successful strategies while considering scaling up operations to capitalize on the growth trend."
            # Use the same seasonal months as main_explanation for consistency
            strongest_month_names = [month for month, _ in seasonal['strongest_months'][:2]] if seasonal['strongest_months'] else ['peak months']
            seasonal_impact_text = f"Sales peak in {', '.join(strongest_month_names)} with strong seasonal support. Maximize marketing investment during these high-performance months."
            historical_context_text = f"Current sales performance is {prediction_change:+.1f}% above forecast expectations, demonstrating excellent market execution."
            performance_trend_text = "Historical performance indicators show positive momentum with upward trending patterns suggesting continued success."
        else:
            trend_explanation_text = f"Sales are maintaining stability with a {analysis_summary['trend_momentum']} forecast change. This steady performance indicates consistent market positioning and reliable demand."
            trend_insights_text = "Continue current operational approach while exploring opportunities for gradual growth and market expansion."
            # Use the same seasonal months as main_explanation for consistency
            strongest_month_names = [month for month, _ in seasonal['strongest_months'][:2]] if seasonal['strongest_months'] else ['peak months']
            seasonal_impact_text = f"Sales peak in {', '.join(strongest_month_names)} providing predictable seasonal lift. Plan marketing activities around these consistent patterns."
            historical_context_text = f"Current sales performance is {prediction_change:+.1f}% relative to forecast expectations, showing stable and predictable business patterns."
            performance_trend_text = "Historical performance demonstrates consistent patterns that support reliable business planning and forecasting."
        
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

- Market Trends: {trends['trend_direction']} trend with {analysis_summary['trend_momentum']} forecast change
  - Recent performance: {trends['trend_explanation']}

- Market Stability: {volatility['predictability']} predictability
  - {volatility['volatility_explanation']}
  - {volatility['stability_trend']}

- Historical Context: {analysis_summary['data_span']} of historical data
  - {historical['historical_context']}

TASK: Create SIMPLE, CLEAR analysis sections. Use plain business language, not technical jargon. Keep explanations detailed and actionable for the main analysis, but make strategic recommendations concise:

{{
  "seasonal_analysis": {{
    "seasonal_impact": "{seasonal_impact_text}",
    "seasonal_strength": "{seasonal['seasonal_strength']}",
    "peak_months": ["{', '.join([month for month, _ in seasonal['strongest_months'][:2]])}"],
    "additional_insights": "Plan inventory levels and marketing campaigns around these peak months to maximize revenue opportunities."
  }},
  "trend_analysis": {{
    "trend_explanation": "{trend_explanation_text}",
    "trend_direction": "{trends['trend_direction']}", 
    "momentum": "{analysis_summary['trend_momentum']}",
    "trend_insights": "{trend_insights_text}"
  }},
  "volatility_analysis": {{
    "volatility_explanation": "Sales patterns show {volatility['predictability'].lower()} predictability with month-to-month variations. This means you should expect some natural fluctuations in demand.",
    "stability_trend": "Recent months show better stability trends, making forecasts more reliable for planning purposes.",
    "predictability": "{volatility['predictability']}",
    "risk_insight": "Maintain flexible inventory levels and consider safety stock to handle demand swings effectively."
  }},
  "historical_analysis": {{
    "historical_context": "{historical_context_text}",
    "data_span_months": {historical['data_span_months']},
    "yoy_patterns": {historical['yoy_patterns'] if historical['yoy_patterns'] else ['No multi-year data available']},
    "performance_trend": "{performance_trend_text}"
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


def generate_explainable_forecast(data, product_name, predicted_revenue, confidence, enhanced_current_revenue=None):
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
        monthly_data, product_name, predicted_revenue, confidence, enhanced_current_revenue
    )
    
    return reasoning