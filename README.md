# ML E-Commerce
# 🛒 AI-Powered Sales Forecasting System

A modern, real-time sales forecasting application that combines machine learning predictions with explainable AI insights to help businesses make data-driven decisions.

## ✨ What This System Does

This application analyzes your sales data and provides:

- **📊 Accurate Sales Forecasts**: Predicts revenue, units sold, and pricing trends
- **🧠 Explainable AI**: Uses Groq AI (Llama 3.3 70B) to explain _why_ predictions were made
- **📈 Real-time Analysis**: Upload CSV data and get instant insights
- **⚡ Optimized Performance**: 8x faster ML training with streamlined algorithms
- **🎯 Category-based Intelligence**: Analyzes 17 sub-categories for precise forecasting

## 🚀 Current Features

### Sales Forecasting Engine

- **FastForecaster**: Optimized single Lasso model for speed and accuracy
- **Dynamic Predictions**: Monthly revenue, units, and growth rate forecasting
- **Risk Assessment**: Demand risk analysis with confidence intervals

### Explainable AI Dashboard

- **Seasonal Analysis**: Identifies peak months and seasonal patterns
- **Market Trends**: Explains growth direction and momentum
- **Volatility Assessment**: Analyzes market stability and predictability
- **Historical Context**: Leverages multi-year data patterns for insights

### Interactive Web Interface

- **CSV Upload**: Drag-and-drop data upload with real-time processing
- **Data Preview**: Instant visualization of uploaded datasets
- **Progressive Loading**: Smooth UX with staged AI insight generation
- **Responsive Design**: Clean, modern interface built with Next.js and Tailwind

## 🏗️ Architecture

```
Sales Forecast/
├── SF.ipynb           # Jupyter notebook for ML experimentation
└── data.csv          # Sample sales dataset

Website/
├── api_server.py     # Flask API backend
├── enhanced_ml.py    # FastForecaster ML engine
├── explainable_ai.py # Groq-powered AI explanations
├── app/              # Next.js frontend
└── components/       # React components
    ├── SalesForecasting.tsx  # Main dashboard
    └── CSVUploader.tsx       # File upload component
```

## ⚙️ Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Groq API key (for AI explanations)

### 1. Backend Setup

```bash
cd Website
pip install -r requirements.txt

# Set up environment variables
echo "GROQ_API_KEY=your_groq_api_key_here" > .env

# Start the API server
python api_server.py
```

### 2. Frontend Setup

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

### 3. Access the Application

- Frontend: http://localhost:3000
- API: http://localhost:5000

## 📊 How It Works

1. **Upload Data**: Drop your sales CSV file (requires columns: Sales, Product Name, Sub-Category, Order Date)

2. **ML Processing**: The FastForecaster analyzes patterns across 17 sub-categories using:

   - Seasonal decomposition
   - Trend analysis
   - Feature engineering (60 optimized features)
   - Lasso regression for predictions

3. **AI Explanations**: Groq AI generates human-readable explanations covering:

   - Why this forecast was made
   - Seasonal impact factors
   - Market trend analysis
   - Risk assessment

4. **Interactive Results**: View predictions with confidence intervals, growth rates, and actionable insights

## 🎯 Key Performance Metrics

- **8x Faster**: Optimized from ensemble models to single Lasso model
- **Sub-second Predictions**: Real-time forecasting for 17+ categories
- **AI-Enhanced**: Dynamic explanations powered by Groq's Llama 3.3 70B
- **Production Ready**: Clean architecture with error handling and validation

## 🔧 Technical Highlights

- **ML Engine**: Single-model architecture for optimal speed/accuracy balance
- **API Design**: RESTful Flask backend with comprehensive error handling
- **Frontend**: Modern React with TypeScript, progressive loading, and responsive design
- **AI Integration**: Real-time natural language explanations via Groq API
- **Data Processing**: Efficient pandas-based pipeline with built-in validation

## 📈 Use Cases

Perfect for businesses needing:

- Monthly sales planning and budgeting
- Inventory management optimization
- Market trend analysis and reporting
- Data-driven decision making with AI insights
- Quick "what-if" scenario analysis

---

_Built with FastForecaster ML engine, Groq AI explanations, and modern web technologies for real-time sales intelligence._
