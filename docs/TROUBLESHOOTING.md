# ✅ ISSUE RESOLVED: Module Import Error Fixed

## Problem
The Streamlit app was showing:
```
ModuleNotFoundError: No module named 'explainability'
```

## Common Errors

### "Error loading model: No module named 'lightgbm'"

**Problem**: LightGBM (or other packages) not installed in the virtual environment.

**Solution**:
```powershell
# Install all dependencies from requirements.txt
cd "<PROJECT_ROOT>"
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Or run the setup script:
```powershell
.\install_dependencies.ps1
```

### "ModuleNotFoundError: No module named 'explainability'"?
**Solution**: You must run Streamlit from the **project root**, not from `src/frontend`!

```powershell
# Correct way:
cd "<PROJECT_ROOT>"
& ".\.venv\Scripts\python.exe" -m streamlit run src/frontend/app.py
```

### "Failed to load model and data"

**Causes**:
1. Missing packages (lightgbm, pandas, numpy)
2. Model files not found
3. Data files not found

**Solution**:
```powershell
# 1. Install all dependencies
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt

# 2. Verify model files exist:
#    - model_artifacts/ProductUI_Model_Improved.pkl
#    - model_artifacts/model_info.json
#    - model_artifacts/model_improvement_info.json

# 3. Verify data file exists:
#    - outputs/final_modeling_data_corrected.csv
```

---

## Root Cause
**Running Streamlit from the wrong directory!** 

When you run Streamlit from `src/frontend/`, Python can't find the `src/backend/` folder because it's a sibling directory, not in the Python path.

## Solution
✅ **Run Streamlit from the PROJECT ROOT**, not from subdirectories!

### ✅ Correct Way (From Project Root):
```powershell
cd "<PROJECT_ROOT>"
& "<PROJECT_ROOT>/.venv/Scripts/python.exe" -m streamlit run src/frontend/app.py
```

### ❌ Wrong Way (From Frontend Folder):
```powershell
cd "<PROJECT_ROOT>\src\frontend"
streamlit run app.py  # ❌ This won't work!
```

---

## Easy Startup Options

### Option 1: Double-click the batch file
Simply double-click: **`start_app.bat`**

### Option 2: PowerShell script
```powershell
.\start_app.ps1
```

### Option 3: Manual command
```powershell
cd "<PROJECT_ROOT>"
& ".\.venv\Scripts\python.exe" -m streamlit run src/frontend/app.py
```

---

## Why This Happens

### Directory Structure:
```
Product Camp/              ← RUN FROM HERE! ✅
├── .venv/                 ← Virtual environment (keep only this one!)
├── src/
│   ├── backend/
│   │   ├── explainability.py  ← Python needs to find this
│   │   └── main.py
│   └── frontend/
│       └── app.py         ← This imports explainability
├── start_app.bat          ← NEW: Easy startup
└── start_app.ps1          ← NEW: Easy startup
```

When you run from `frontend/`, Python's working directory is `src/frontend/`, and it can't see `src/backend/` as a module.

When you run from the **project root** (`Product Camp/`), Python can properly resolve:
- `src/backend/explainability.py` ✅
- `src/backend/main.py` ✅

---

## About the .venv Folder

### What is .venv?
A **virtual environment** - an isolated Python installation for this project with its own packages.

### Should you have multiple .venv folders?
**NO!** Only keep ONE .venv in the **project root**.

### If you accidentally created .venv in subdirectories:
```powershell
# Safe to delete these:
Remove-Item "src/.venv" -Recurse -Force
Remove-Item "src/frontend/.venv" -Recurse -Force
Remove-Item "src/backend/.venv" -Recurse -Force

# Keep only this one:
# <PROJECT_ROOT>\.venv  ✅
```

---

## Verification

### ✅ App is Working Now!
The app should be running at: **http://localhost:8501**

### Test It:
1. Open browser to http://localhost:8501
2. Select two teams from sidebar
3. Click "Get Optimal Team"
4. You should see the recommended XI!

---

## Key Takeaways

1. ✅ **Always run from project root**
2. ✅ **Use provided startup scripts** (`start_app.bat` or `start_app.ps1`)
3. ✅ **Only one .venv folder** (in project root)
4. ✅ **Don't cd into src/frontend** before running

---

## Updated Commands Summary

### Starting the App:
```powershell
# Easy way (double-click):
start_app.bat

# Or from command line:
cd "<PROJECT_ROOT>"
& ".\.venv\Scripts\python.exe" -m streamlit run src/frontend/app.py
```

### Installing Packages:
```powershell
cd "<PROJECT_ROOT>"
& ".\.venv\Scripts\python.exe" -m pip install <package-name>
```

### Running Backend API (Optional):
```powershell
cd "<PROJECT_ROOT>"
& ".\.venv\Scripts\python.exe" src/backend/main.py
```

---

## 🔧 Environment Setup Issues

### Multiple Python Environments Problem

**Issue**: Packages installed but still getting "ModuleNotFoundError"

**Root Cause**: Multiple Python installations on your system:
1. **System Python**: `C:\Users\[username]\AppData\Local\Programs\Python\Python313\python.exe`
2. **Project venv**: `C:\Users\[username]\OneDrive\Coding\Product Camp\.venv\Scripts\python.exe`

When you run `python` or `pip install`, they might install into the **WRONG Python** environment!

**Solution**: Always use the FULL PATH to your project's Python:

```powershell
# ✅ Correct way (use full path):
& "C:\Users\[username]\OneDrive\Coding\Product Camp\.venv\Scripts\python.exe" -m pip install lightgbm

# ❌ Wrong way (might use system Python):
python -m pip install lightgbm
pip install lightgbm
```

**Best Practice**:
```powershell
# Always run from project root with full path:
cd "C:\Users\[username]\OneDrive\Coding\Product Camp"
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" -m streamlit run src/frontend/app.py
```

### Verifying the Correct Environment

```powershell
# Check which Python is being used:
& ".\.venv\Scripts\python.exe" -c "import sys; print(sys.executable)"

# Should output: C:\Users\[username]\OneDrive\Coding\Product Camp\.venv\Scripts\python.exe

# Verify packages are installed in correct location:
& ".\.venv\Scripts\python.exe" -m pip list
```

### Virtual Environment Not Activating

If `Activate.ps1` doesn't work:

```powershell
# Check PowerShell execution policy:
Get-ExecutionPolicy

# If "Restricted", change it:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try activating again:
.\.venv\Scripts\Activate.ps1
```

**Alternative**: Don't activate the venv, just use full paths:
```powershell
# Works without activation:
& ".\.venv\Scripts\python.exe" -m streamlit run src/frontend/app.py
```

---

## 🎉 Your App is Ready!

The **IPL Fantasy Team Recommender** is now fully operational!

Enjoy building your fantasy cricket teams! 🏏🏆
