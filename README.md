# 🏏 IPL Fantasy Team Recommender

## AI-Powered Fantasy Cricket Team Selection with Explainability

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![LightGBM](https://img.shields.io/badge/LightGBM-4.6.0-green.svg)](https://lightgbm.readthedocs.io/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.50.0-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **An end-to-end ML application that recommends optimal IPL fantasy cricket teams using predictive modeling, constraint-based optimization, and SHAP explainability.**

---

## 🎯 What This Does

Select an optimal 11-player fantasy cricket team from two competing IPL teams, subject to real-world constraints:
- **Predict** fantasy points using machine learning (27 engineered features)
- **Optimize** team selection with linear programming (budget, roles, team limits)
- **Explain** selections using SHAP values
- **Deliver** through an intuitive Streamlit interface

---

## ✨ Key Features

- 🤖 **LightGBM Model**: Predicts fantasy points (MAE: 23.96)
- 🎯 **Smart Optimization**: PuLP solver respects all fantasy cricket rules
- 💡 **Explainable AI**: SHAP values show why each player was selected
- ⚡ **Fast**: Sub-second team optimization
- 🎨 **Beautiful UI**: Interactive Streamlit app with live visualizations

---

## 🚀 Quick Start

### 1. Install Dependencies
```powershell
.\scripts\install_dependencies.ps1
```

### 2. Launch App
```powershell
.\scripts\start_app.ps1
```
Or simply double-click `scripts\start_app.bat`

The app opens at **http://localhost:8501**

---

## 📖 How to Use

1. **Select Teams**: Choose Team 1 and Team 2 from dropdowns
2. **Optimize**: Click "Get Optimal Team" button
3. **Review Results**: See 11 recommended players with budget/role breakdown
4. **Understand Why**: View SHAP explanations for any player
5. **Export**: Download team as CSV or JSON

---

## 📁 Project Structure

```
ipl-fantasy-predictor/
├── scripts/                  # Utility scripts
│   ├── start_app.ps1        # 🚀 Launch app (PowerShell)
│   ├── start_app.bat        # 🚀 Launch app (Windows)
│   ├── install_dependencies.ps1
│   └── eval.py              # Model evaluation
│
├── src/
│   ├── backend/
│   │   ├── main.py          # FastAPI server + optimization
│   │   └── explainability.py # SHAP module
│   └── frontend/
│       └── app.py           # Streamlit UI (main app)
│
├── model_artifacts/
│   ├── ProductUI_Model_Improved.pkl  # Trained model (not in Git)
│   ├── model_info.json               # Feature names
│   └── model_improvement_info.json   # Config (shift_value: 7.0)
│
├── notebooks/               # Model development
│   ├── model-improvement.ipynb
│   ├── team-selector-solver.ipynb
│   └── fix-player-roles.ipynb
│
├── data/                    # Training data (not in Git)
│   ├── player_roles_by_season.csv
│   └── player_roles_global.csv
│
├── docs/                    # Documentation
│   ├── MODEL.md             # Model details & performance
│   ├── QUICKSTART.md        # Detailed setup guide
│   ├── TROUBLESHOOTING.md   # Common issues
│   └── CHALLENGES_USP.md    # Technical deep-dive
│
└── requirements.txt         # Python dependencies
```

---

## 🎯 Model Performance

| Metric | Value | Notes |
|--------|-------|-------|
| **MAE** | 23.96 | Mean Absolute Error (fantasy points) |
| **R²** | 0.027 | Low due to cricket's inherent unpredictability |
| **Algorithm** | LightGBM | With log(y+7) transformation |
| **Features** | 27 | Recent form, career stats, venue/opponent history |
| **Training Data** | 24,603 | Player-match records from IPL 2024-2025 |

**Top Features**: `fp_avg_last_3`, `fp_avg_last_5`, `career_fp_avg`, `credit`, `consistency_score`

See [docs/MODEL.md](docs/MODEL.md) for detailed analysis.

---

## 🛠️ Tech Stack

**ML & Data**: Python 3.13, Pandas, NumPy, LightGBM, Scikit-learn, Optuna  
**Optimization**: PuLP (CBC solver)  
**Explainability**: SHAP  
**Backend**: FastAPI (optional API)  
**Frontend**: Streamlit  
**Visualization**: Matplotlib, Seaborn  

---

## 💡 Unique Selling Points

1. **Explainable AI**: First fantasy cricket app with SHAP explanations
2. **Fast Optimization**: Sub-second constraint solving for 250+ players
3. **Honest Approach**: Transparent about cricket's unpredictability
4. **End-to-End Pipeline**: Data → Features → Model → Optimization → UI
5. **Production Ready**: Clean code, comprehensive docs, tested

See [docs/CHALLENGES_USP.md](docs/CHALLENGES_USP.md) for technical deep-dive.

---

## 📚 Documentation

- **[Quick Start Guide](docs/QUICKSTART.md)**: Detailed installation and usage
- **[Model Details](docs/MODEL.md)**: Architecture, features, performance metrics
- **[Troubleshooting](docs/TROUBLESHOOTING.md)**: Common issues and solutions
- **[Challenges & USPs](docs/CHALLENGES_USP.md)**: Technical challenges and innovations

---

## 🧪 Evaluation

Run the evaluation script to test model performance on test matches:

```powershell
& ".\.venv\Scripts\python.exe" .\scripts\eval.py
```

Generates `eval_summary.csv` with predicted vs. actual fantasy points.

---

## 📝 Constraints & Rules

The optimizer respects all IPL fantasy cricket rules:

- **Team Size**: Exactly 11 players
- **Budget**: ≤100 fantasy credits
- **Wicket-Keepers**: 1-4 players
- **Batsmen**: 3-6 players
- **All-Rounders**: 1-4 players
- **Bowlers**: 3-6 players
- **Team Balance**: Max 7 players from one team

---

## 🤝 Contributing

This is a portfolio project, but suggestions are welcome! Open an issue or submit a pull request.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **IPL Data**: Historical match data from IPL 2024-2025 seasons
- **Libraries**: LightGBM, PuLP, SHAP, Streamlit, FastAPI teams
- **Inspiration**: Fantasy cricket platforms like Dream11

---

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Built with ❤️ for fantasy cricket enthusiasts and ML practitioners**
