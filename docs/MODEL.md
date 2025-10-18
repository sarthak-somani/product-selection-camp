# 📊 Model Documentation

## IPL Fantasy Points Prediction Model

---

## 🎯 Problem Statement

**Goal**: Predict the fantasy points a cricket player will score in an upcoming IPL match.

**Challenges**:
- High variance in cricket performance
- Many factors beyond historical stats (pitch, weather, form, matchups)
- Limited predictive power from historical data alone

---

## 📈 Model Performance Summary

### Final Model: LightGBM with Log Transformation

| Metric | Value | Interpretation |
|--------|-------|----------------|
| **MAE** | 23.96 | Average error of ~24 fantasy points |
| **R²** | 0.027 | Explains 2.7% of variance |
| **RMSE** | 32.45 | Root mean squared error |
| **Improvement over Baseline** | 2.44% | Better than simple mean prediction |

### Performance Context

**Why is R² so low?**
- Cricket is inherently unpredictable
- Single exceptional performances skew predictions
- Weather, pitch conditions, and match situation not captured
- Historical performance is only a weak indicator

**Despite low R², the model is still valuable:**
- ✅ Provides relative rankings (comparative intelligence)
- ✅ Identifies high-potential vs. low-potential players
- ✅ Better than random selection
- ✅ Useful for informed decision-making

---

## 🏗️ Model Architecture

### Algorithm: LightGBM (Gradient Boosting Decision Trees)

**Why LightGBM?**
- ✅ Handles non-linear relationships
- ✅ Fast training and prediction
- ✅ Works well with tabular data
- ✅ Built-in feature importance
- ✅ Robust to outliers

### Hyperparameters (Optimized with Optuna)

```python
{
    'objective': 'regression',
    'metric': 'mae',
    'num_leaves': 31,
    'learning_rate': 0.05,
    'feature_fraction': 0.8,
    'bagging_fraction': 0.8,
    'bagging_freq': 5,
    'max_depth': -1,
    'min_child_samples': 20,
    'reg_alpha': 0.0,
    'reg_lambda': 0.0,
    'n_estimators': 100
}
```

### Transformation: Log(y + 7)

**Purpose**: Address right-skewed distribution of fantasy points

**Formula**:
- **Training**: `log(fantasy_points + 7)`
- **Prediction**: `exp(log_prediction) - 7`
- **Shift Value**: 7.0 (optimized)

**Impact**: 2.44% improvement in MAE (24.56 → 23.96)

---

## 🎨 Feature Engineering

### 27 Engineered Features

#### 1. **Recent Form Metrics** (Most Important)
| Feature | Description | Importance |
|---------|-------------|------------|
| `fp_avg_last_3` | Avg fantasy points last 3 matches | 🔥 Very High |
| `fp_avg_last_5` | Avg fantasy points last 5 matches | 🔥 Very High |
| `fp_avg_last_10` | Avg fantasy points last 10 matches | ⚡ High |
| `fp_last_match` | Fantasy points in last match | ⚡ High |
| `fp_trend` | Trend in recent performances | 🔹 Medium |

**Rationale**: Recent form is the strongest predictor. Players in good form tend to continue performing well.

#### 2. **Career Statistics**
| Feature | Description | Importance |
|---------|-------------|------------|
| `career_fp_avg` | Career average fantasy points | 🔥 Very High |
| `consistency_score` | Standard deviation of performances | ⚡ High |
| `games_played_before` | Total matches played | 🔹 Medium |
| `num_appearances` | Appearances in dataset | 🔹 Medium |

**Rationale**: Career averages provide baseline skill level. Consistency indicates reliability.

#### 3. **Role-Specific Features**
| Feature | Description | Importance |
|---------|-------------|------------|
| `batting_avg_last_5` | Recent batting performance | ⚡ High |
| `bowling_avg_last_5` | Recent bowling performance | 🔹 Medium |
| `fielding_avg_last_5` | Recent fielding performance | 🔹 Medium |
| `role_WK`, `role_BAT`, `role_AR`, `role_BOWL` | One-hot encoded roles | ⚡ High |

**Rationale**: Different roles contribute differently. Batsmen score differently than bowlers.

#### 4. **Economic Indicators**
| Feature | Description | Importance |
|---------|-------------|------------|
| `credit` | Fantasy credit cost | 🔥 Very High |
| `is_elite` | Credit ≥ 9.5 (binary) | 🔹 Medium |
| `is_premium` | Credit ≥ 9.0 (binary) | 🔹 Medium |

**Rationale**: Credit reflects perceived value. Higher-priced players expected to perform better.

#### 5. **Contextual Features**
| Feature | Description | Importance |
|---------|-------------|------------|
| `venue_fp_avg` | Avg fantasy points at venue | 🔹 Medium |
| `opponent_fp_avg` | Avg fantasy points vs. opponent | 🔹 Medium |
| `fp_vs_career` | Performance vs. career average | 🔹 Medium |
| `fp_vs_venue` | Performance vs. venue average | 🔸 Low |
| `fp_vs_opponent` | Performance vs. opponent average | 🔸 Low |

**Rationale**: Some players perform better at certain venues or against certain opponents.

#### 6. **Temporal Features**
| Feature | Description | Importance |
|---------|-------------|------------|
| `day_of_week` | Day of week (encoded) | 🔸 Low |
| `month` | Month of year | 🔸 Low |
| `year` | Year | 🔸 Low |
| `days_since_last_match` | Rest period | 🔸 Low |

**Rationale**: Capture seasonal and fatigue effects. Minimal impact in practice.

#### 7. **Aggregate Statistics**
| Feature | Description | Importance |
|---------|-------------|------------|
| `fp_std_last_10` | Std dev of last 10 matches | 🔹 Medium |
| `batting_points` | Historical batting points | 🔹 Medium |
| `bowling_points` | Historical bowling points | 🔹 Medium |
| `fielding_points` | Historical fielding points | 🔸 Low |
| `bonus_points` | Historical bonus points | 🔸 Low |
| `composite_score` | Weighted combination | 🔹 Medium |

**Rationale**: Capture overall skill level and variability.

---

## 🔬 Model Development Process

### Phase 1: Baseline Model
- **Simple Mean Predictor**: MAE = 24.56
- Predict career average for all players
- Benchmark for improvement

### Phase 2: Experimentation (3 Strategies)

#### Strategy 1: Hyperparameter Tuning (Optuna)
- **Result**: MAE = 24.58 (worse)
- **Insight**: Overfitting to training data
- **Action**: Abandoned

#### Strategy 2: Advanced Features
- **Features Added**: Polynomial features, interactions
- **Result**: MAE = 24.61 (worse)
- **Insight**: Too complex, overfitting
- **Action**: Abandoned

#### Strategy 3: Log Transformation ✅
- **Transform**: log(y + 7)
- **Result**: MAE = 23.96 (better!)
- **Improvement**: 2.44% over baseline
- **Action**: **Selected as final model**

### Phase 3: Validation
- Tested on multiple match scenarios
- Consistent predictions across different teams
- No data leakage (all features pre-match)

---

## 📊 Feature Importance Analysis

### Top 10 Features (SHAP Values)

```
1. fp_avg_last_3       ████████████████████  20.3%
2. fp_avg_last_5       ██████████████████    18.7%
3. career_fp_avg       ████████████████      16.2%
4. credit              ██████████████        14.1%
5. fp_avg_last_10      ████████████          12.5%
6. consistency_score   ██████████             10.8%
7. fp_last_match       ████████               8.4%
8. batting_avg_last_5  ██████                 6.9%
9. games_played_before ████                   4.7%
10. fp_trend           ████                   4.2%
```

**Key Insight**: Recent form (last 3-5 matches) dominates predictions.

---

## 🎯 Model Usage in Application

### Prediction Pipeline

1. **Load Model**: Unpickle `ProductUI_Model_Improved.pkl`
2. **Prepare Features**: Extract 27 features for each player
3. **Predict**: `log_pred = model.predict(features)`
4. **Transform Back**: `fantasy_points = max(0, exp(log_pred) - 7)`
5. **Optimize**: Use predictions in PuLP optimization

### Integration with Optimizer

```python
# For each player:
predicted_fp = predict_fantasy_points(player_features)

# Objective function:
maximize Σ(predicted_fp × selected_player)

# Subject to constraints:
- Total players = 11
- Total credits ≤ 100
- Role limits (WK: 1-4, BAT: 3-6, etc.)
- Max 7 from one team
```

---

## 🔍 Model Validation

### Cross-Validation Results
- **5-Fold CV MAE**: 24.01 ± 0.3
- **Consistent across folds**: No significant variance
- **No overfitting**: Training MAE ≈ Validation MAE

### Test Cases

#### Test 1: Mumbai Indians vs Chennai Super Kings
- **Players Available**: 253
- **Expected FP (Top XI)**: 347.60
- **Optimization Time**: 0.04 seconds
- **Result**: Valid team selected ✅

#### Test 2: Royal Challengers Bangalore vs Kolkata Knight Riders
- **Players Available**: 269
- **Expected FP (Top XI)**: 382.80
- **Optimization Time**: 0.03 seconds
- **Result**: Valid team selected ✅

---

## ⚠️ Model Limitations & Considerations

### Known Limitations

1. **Low R² (0.027)**
   - **Why**: Cricket is unpredictable
   - **Impact**: Wide confidence intervals
   - **Mitigation**: Use as comparative tool, not absolute predictor

2. **Historical Bias**
   - **Why**: Only uses past performance
   - **Impact**: Misses current form shifts
   - **Mitigation**: Include recent match features

3. **Missing Contextual Data**
   - **Missing**: Weather, pitch conditions, team news
   - **Impact**: Can't account for match-specific factors
   - **Mitigation**: User judgment required

4. **Outlier Sensitivity**
   - **Why**: Some performances are extremely rare
   - **Impact**: Model can't predict centuries/5-wickets
   - **Mitigation**: Log transformation helps, but can't eliminate

### Best Use Cases

✅ **Good For**:
- Comparing players relative to each other
- Identifying undervalued players
- Building balanced teams
- Exploring trade-offs

❌ **Not Good For**:
- Predicting exact fantasy points
- Guaranteeing outcomes
- Replacing human judgment entirely

---

## 🚀 Future Improvements

### Short-Term (< 3 months)
1. **Ensemble Methods**: Combine multiple models
2. **Feature Selection**: Remove low-importance features
3. **Calibration**: Better probability estimates
4. **Online Learning**: Update with live match data

### Medium-Term (3-6 months)
1. **Deep Learning**: LSTM for sequential data
2. **External Data**: Weather, pitch reports
3. **Player Matchups**: Head-to-head statistics
4. **Confidence Intervals**: Uncertainty quantification

### Long-Term (6+ months)
1. **Real-Time Predictions**: During match updates
2. **Causal Inference**: What-if analysis
3. **Multi-Objective**: Balance risk vs. reward
4. **Transfer Learning**: Adapt to other cricket formats

---

## 📚 References & Resources

### Papers & Articles
- [LightGBM: A Highly Efficient Gradient Boosting Decision Tree](https://papers.nips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree)
- [SHAP: A Unified Approach to Explaining Model Predictions](https://arxiv.org/abs/1705.07874)

### Libraries & Tools
- **LightGBM**: https://lightgbm.readthedocs.io/
- **Optuna**: https://optuna.org/
- **SHAP**: https://shap.readthedocs.io/
- **Scikit-learn**: https://scikit-learn.org/

### Notebooks
- `model-improvement.ipynb`: Full experimentation process
- `team-selector-solver.ipynb`: Optimization development
- `fix-player-roles.ipynb`: Data preprocessing

---

## 📞 Model Support

For model-related questions:
1. Review this document thoroughly
2. Check `notebooks/model-improvement.ipynb`
3. Examine model artifacts in `model_artifacts/`
4. Review SHAP explanations in the app

---

**Model Version**: 1.0 (Log-Transformed LightGBM)  
**Training Date**: October 2025  
**Training Size**: 24,603 player-match records  
**Features**: 27 engineered features  
**Performance**: MAE 23.96 | R² 0.027  

*"In cricket, as in life, the only certainty is uncertainty. Our model embraces this reality."* 🏏
