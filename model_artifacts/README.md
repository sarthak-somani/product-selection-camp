# Model Artifacts

This folder contains trained models and configuration files for the IPL Fantasy Team Predictor.

## Files

### `ProductUI_Model_Improved.pkl` ⚠️ (Not in Git)
- **Type**: LightGBM Regressor
- **Target**: Fantasy Points (log-transformed)
- **Features**: 27 historical metrics
- **Performance**: MAE 23.96, R² 0.027
- **Size**: ~50 MB (excluded from Git)

**To rebuild**: Run `notebooks/model-improvement.ipynb`

### `model_info.json` ✅
Feature names and model metadata (tracked in Git)

### `model_improvement_info.json` ✅
Log transformation config: `shift_value: 7.0` (tracked in Git)

### `team_selector_config.json` ✅
Optimization constraints for PuLP solver (tracked in Git)

---

## Usage

The model predicts fantasy points using pre-match historical data only. To train from scratch, see `notebooks/model-improvement.ipynb`.
