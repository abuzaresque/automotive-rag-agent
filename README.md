#  AutoAgent: AI-Powered Car Inventory Chatbot

An intelligent conversational AI system designed to transform pre-owned car dealerships by providing seamless car search, analytics, and automated ordering through natural language interactions.

## ✨ Features

- **🤖 Conversational AI**: Powered by Groq LLM for human-like interactions
- **🔍 Smart Filtering**: Advanced multi-criteria car search (price, brand, fuel, year, etc.)
- **📊 Analytics Dashboard**: Real-time inventory insights and business metrics
- **🔎 Semantic Search**: AI-driven recommendations for vague or descriptive queries
- **📧 Automated Ordering**: Secure email-based order processing with professional templates
- **📈 Agent Evaluation**: Comprehensive benchmarking and performance testing
- **💾 Data Management**: Excel/CSV-based tracking for orders and shortlists

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **AI/ML**: LangChain, Groq LLM, FAISS Vector Database
- **Data Handling**: Pandas, NumPy
- **Communication**: SMTP with HTML Email Templates
- **Storage**: CSV/Excel Files, FAISS Index

## 📋 Requirements

- Python 3.8 or higher
- Groq API Key
- Gmail Account (for email features)

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/abuzaresque/automotive-rag-agent.git
cd automotive-rag-agent
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Setup

#### API Configuration
1. Obtain Groq API key from [Groq Console](https://console.groq.com/)
2. Edit `utils/config.py`:
```python
GROQ_API_KEY = "your-groq-api-key-here"
```

#### Email Setup
Configure email settings in `utils/config.py`:
```python
SENDER_EMAIL = "your-email@gmail.com"
SENDER_PASSWORD = "your-app-password"  # Use Gmail App Password
RECEIVER_EMAILS = ["dealer1@email.com", "dealer2@email.com"]
```

### 4. Data Preparation
Place car inventory data in `data/pre-owned cars.csv` with required columns:
- make_year, brand, model, price, km_driven, transmission, fuel_type, engine_capacity, ownership, overall_cost, etc.

### 5. Initialize FAISS Index
```bash
python -c "from utils.data_loader import build_faiss_index; build_faiss_index()"
```

## 🎯 How to Use

### Launch Application
```bash
streamlit run app.py
```

### Sample Interactions

#### Car Filtering
```
"Show me manual SUVs under 5 lakhs"
"Find diesel cars from 2019 onwards"
"List Toyota cars registered in Maharashtra"
```

#### Analytics Queries
```
"What's the average car price?"
"Total number of vehicles in inventory?"
"Display dead stock items"
```

#### Semantic Recommendations
```
"I want a safe family sedan for daily commute"
"Recommend cars suitable for long drives"
"Any eco-friendly vehicle options?"
```

#### Order Placement
```
"Name: Jane Smith, Email: jane@email.com, Message: Urgent delivery. Purchase the Honda City."
```

## 📁 Directory Structure

```
Agentic_project/
├── app.py                          # Streamlit Web App
├── evaluate_agent.py               # Agent Performance Testing
├── requirements.txt                # Dependency List
├── README.md                       # This Documentation
├── data/
│   ├── pre-owned cars.csv          # Main Car Dataset
│   ├── evaluation_report.csv       # Evaluation Results
│   ├── Final_Agent_Benchmark.csv   # Benchmark Data
│   ├── Orders_Database.xlsx        # Order Records
│   └── Shortlisted_Cars.xlsx       # Shortlisted Vehicles
├── faiss_car_index/                # Vector Search Index
│   ├── index.faiss
│   └── index.pkl
├── models/
│   └── agent_engine.py             # AI Agent Configuration
└── utils/
    ├── config.py                  # API Keys & Settings
    ├── data_loader.py             # Data Loading Utilities
    └── tools.py                   # Agent Tool Functions
```

## 🧠 System Architecture

### Key Components

1. **AI Agent** (`models/agent_engine.py`)
   - LangChain-powered agent with tool integration
   - Groq LLM for intelligent reasoning
   - Built-in safety checks for transactions

2. **Tool Library** (`utils/tools.py`)
   - `filter_dataset`: Parameter-based car filtering
   - `search_car_inventory`: Vector similarity search
   - `analyze_dataset_stats`: Statistical analysis
   - `place_order_email`: Email order processing
   - `save_shortlist_excel`: Excel export tool

3. **Security Measures**
   - Email address validation
   - Mandatory user information checks
   - Unauthorized transaction prevention

### Workflow Overview

```
User Input → Query Analysis → Tool Matching → Parameter Parsing → AI Response
```

## 🧪 Testing & Evaluation

Execute full agent assessment:
```bash
python evaluate_agent.py
```

Assessment includes:
- **Filtering Precision**: Query parameter accuracy
- **Tool Usage**: Appropriate function selection
- **Safety Checks**: Protocol adherence
- **Output Quality**: Response completeness

Outputs saved to `data/Final_Agent_Benchmark.csv`.

## ⚙️ Configuration

### AI Settings
- **Temperature**: 0 (deterministic responses)
- **Model**: Llama 3.1 8B Instant (adjustable in `agent_engine.py`)
- **Result Limit**: 10 cars per query

### Email System
- Custom HTML templates
- Automatic Excel logging
- Multiple recipient support

## 🤝 Contribution Guide

1. Fork the project
2. Create feature branch (`git checkout -b feature/new-feature`)
3. Make changes (`git commit -m 'Implement new feature'`)
4. Push branch (`git push origin feature/new-feature`)
5. Submit Pull Request

### Code Standards
- PEP 8 compliance
- Comprehensive docstrings
- Test coverage for new features
- Maintain security protocols

## 📊 Performance Benchmarks

From evaluation suite:
- **Tool Accuracy**: 95%+
- **Parameter Detection**: 90%+
- **Response Quality**: 88%+
- **Query Speed**: <2 seconds

## 🔒 Security Notes

- Secure API key management (not in version control)
- Gmail App Passwords for email
- Comprehensive input sanitization
- Mock email for development testing

## 🙏 Credits

- **LangChain** - Agent framework
- **Groq** - High-speed LLM
- **FAISS** - Vector search engine
- **Streamlit** - Web interface

## 📞 Help & Support

For assistance:
- Open GitHub issue
- Review evaluation logs
- Check agent debug output

---

**Developed by Muhammad Abuzar**
