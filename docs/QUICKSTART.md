# 🎉 IPL Fantasy Team Recommender - READY TO USE!

## ✅ Application Successfully Built!

Your complete IPL Fantasy Team Recommender application is now running!

---

## 🚀 Quick Start

### Starting the Application:

**Option 1: Using the startup script (Easiest)**
```powershell
.\start_app.ps1
```

**Option 2: Manual start**
```powershell
cd "<PROJECT_ROOT>"
& "<PROJECT_ROOT>/.venv/Scripts/python.exe" -m streamlit run src/frontend/app.py
```

**Important**: Always run from the **project root directory**, not from `src/frontend`!

### The app will open at:
**🌐 http://localhost:8501**

### How to use:

1. **Select Teams** (in the sidebar):
   - Choose Team 1 (e.g., Mumbai Indians)
   - Choose Team 2 (e.g., Chennai Super Kings)
   - Optionally specify a match date

2. **Get Recommendation**:
   - Click **"Get Optimal Team"** button
   - Wait ~1-2 seconds for optimization

3. **View Results**:
   - See your recommended Playing XI
   - Check budget usage and role distribution
   - View expected fantasy points

4. **Understand Selections**:
   - Select any player from the dropdown
   - See SHAP explanation (why they were selected)
   - View feature importance chart

5. **Export**:
   - Download team as CSV or JSON

---

## 📊 What You Built

### Backend (src/backend/)
- **main.py**: FastAPI server with REST API
  - POST /recommend_team endpoint
  - Accepts match JSON, returns optimal team
  - ~500ms optimization time
  
- **explainability.py**: SHAP-based explanations
  - Feature attribution for each player
  - Human-readable explanations
  - Visual importance charts

### Frontend (src/frontend/)
- **app.py**: Streamlit interactive UI
  - Team selection interface
  - Visual metrics and charts
  - Player explainability
  - Export functionality

### Complete Pipeline:
```
User Input → Team Selection → 
→ Feature Engineering → 
→ LightGBM Prediction → 
→ PuLP Optimization → 
→ SHAP Explanation → 
→ Beautiful UI Display
```

---

## 🎯 Key Features

### ✅ Complete Constraint Satisfaction
- 11 players
- ≤100 credits
- Role limits: WK (1-4), BAT (3-6), AR (1-4), BOWL (3-6)
- Max 7 from one team

### ✅ Machine Learning
- LightGBM with log transformation
- 27 engineered features
- MAE: 23.96 points

### ✅ Optimization
- PuLP linear programming
- Maximizes expected fantasy points
- Respects all constraints

### ✅ Explainability
- SHAP values for each player
- Top feature importance
- Human-readable rationale

---

## 🔧 Technical Stack

- **Python 3.13**
- **LightGBM** - Gradient boosting model
- **PuLP** - Linear programming
- **FastAPI** - REST API
- **Streamlit** - Interactive UI
- **SHAP** - Explainability
- **Pandas/NumPy** - Data processing

---

## 📁 Project Files

```
Product Camp/
├── src/
│   ├── backend/
│   │   ├── main.py              ← FastAPI server
│   │   └── explainability.py    ← SHAP module
│   └── frontend/
│       └── app.py               ← Streamlit UI ⭐ RUNNING
├── model_artifacts/
│   ├── ProductUI_Model_Improved.pkl
│   ├── model_info.json
│   └── model_improvement_info.json
├── outputs/
│   └── final_modeling_data_corrected.csv
├── notebooks/
│   ├── model-improvement.ipynb
│   ├── team-selector-solver.ipynb
│   └── fix-player-roles.ipynb
├── requirements.txt
├── README.md
└── QUICKSTART.md                ← You are here!
```

---

## 🎮 Test It Out!

### Try these matches:

1. **Mumbai Indians vs Chennai Super Kings**
   - Classic rivalry, many star players
   - Good mix of roles

2. **Royal Challengers Bangalore vs Kolkata Knight Riders**
   - High-scoring teams
   - Excellent batsmen

3. **Sunrisers Hyderabad vs Delhi Capitals**
   - Strong bowling attacks
   - Balanced teams

---

## 📈 Next Steps (Optional Enhancements)

### Want to improve further?

1. **Add More Features**:
   - Recent form (last 5 matches)
   - Venue-specific stats
   - Head-to-head records
   - Weather conditions

2. **Model Improvements**:
   - Ensemble methods
   - Neural networks
   - Time series forecasting

3. **UI Enhancements**:
   - Player comparison tool
   - Historical performance charts
   - Risk analysis dashboard
   - Multiple team suggestions

4. **Deployment**:
   - Deploy to Streamlit Cloud (free!)
   - Deploy API to Heroku/Railway
   - Add user authentication
   - Save favorite teams

---

## 🐛 Troubleshooting

### App won't load?
```bash
# Make sure you're in the project root directory!
cd "<PROJECT_ROOT>"

# Then restart the app
& "<PROJECT_ROOT>/.venv/Scripts/python.exe" -m streamlit run src/frontend/app.py
```

### "ModuleNotFoundError: No module named 'explainability'"?
**Solution**: You must run Streamlit from the **project root**, not from `src/frontend`!

### Missing packages?
```bash
& "<PROJECT_ROOT>/.venv/Scripts/python.exe" -m pip install -r requirements.txt
```

### Model not found?
- Ensure all files in `model_artifacts/` are present
- Check paths in `app.py` and `main.py`

### Multiple .venv folders?
- Only keep the `.venv` in the **project root**
- Delete any `.venv` folders in subdirectories (src/, src/frontend/, etc.)

---

## 🎉 Congratulations!

You've successfully built a complete end-to-end ML application:

✅ Data Engineering & Feature Engineering  
✅ Model Training & Improvement  
✅ Role Correction & Data Quality  
✅ Constraint-Based Optimization  
✅ REST API Backend  
✅ Interactive Frontend  
✅ AI Explainability  
✅ Production-Ready Code  

**This is a portfolio-worthy project!** 🏆

---

## 📞 Support

- Check `README.md` for detailed documentation
- Review notebooks in `notebooks/` for development process
- Test API at: http://localhost:8000/docs (if running FastAPI)

---

**Built with ❤️ using Python, LightGBM, PuLP, FastAPI, Streamlit & SHAP**
