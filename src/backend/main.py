"""
FastAPI Backend for IPL Fantasy Team Recommender
Provides REST API endpoint for team recommendations
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional
import json
import pandas as pd
import numpy as np
import pickle
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

app = FastAPI(
    title="IPL Fantasy Team Recommender API",
    description="API for recommending optimal fantasy cricket teams",
    version="1.0.0"
)

# Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for model and data (loaded once at startup)
MODEL = None
MODEL_INFO = None
FEATURE_COLS = None
DATA = None

def load_model_and_data():
    """Load model, config, and data at startup"""
    global MODEL, MODEL_INFO, FEATURE_COLS, DATA
    
    try:
        # Load model
        model_path = project_root / "model_artifacts" / "ProductUI_Model_Improved.pkl"
        with open(model_path, 'rb') as f:
            MODEL = pickle.load(f)
        
        # Load model improvement info (for shift value)
        improvement_info_path = project_root / "model_artifacts" / "model_improvement_info.json"
        with open(improvement_info_path, 'r') as f:
            MODEL_INFO = json.load(f)
        
        # Load model feature names
        model_config_path = project_root / "model_artifacts" / "model_info.json"
        with open(model_config_path, 'r') as f:
            model_config = json.load(f)
            FEATURE_COLS = model_config['feature_names']
        
        # Load corrected dataset
        data_path = project_root / "outputs" / "final_modeling_data_corrected.csv"
        DATA = pd.read_csv(data_path)
        
        print("✓ Model and data loaded successfully")
        print(f"  - Model: {model_path.name}")
        print(f"  - Shift value: {MODEL_INFO['shift_value']}")
        print(f"  - Features: {len(FEATURE_COLS)}")
        print(f"  - Data records: {len(DATA)}")
        
    except Exception as e:
        print(f"❌ Error loading model/data: {e}")
        raise

@app.on_event("startup")
async def startup_event():
    """Initialize model and data when API starts"""
    load_model_and_data()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "IPL Fantasy Team Recommender API is running",
        "endpoints": {
            "health": "GET /",
            "recommend": "POST /recommend_team"
        }
    }

@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "model_loaded": MODEL is not None,
        "data_loaded": DATA is not None,
        "data_records": len(DATA) if DATA is not None else 0,
        "features": len(FEATURE_COLS) if FEATURE_COLS is not None else 0
    }

def prepare_match_data(
    df: pd.DataFrame,
    team1: str,
    team2: str,
    match_date: Optional[str] = None
) -> pd.DataFrame:
    """
    Prepare player data for a specific match.
    
    Args:
        df: Complete feature dataset
        team1: First team name
        team2: Second team name
        match_date: Optional match date for filtering
    
    Returns:
        DataFrame with players from both teams
    """
    # Filter for players from both teams
    match_df = df[df['team'].isin([team1, team2])].copy()
    
    # If match_date provided, filter to most recent data before that date
    if match_date:
        match_df = match_df[match_df['match_date'] <= match_date]
    
    # Get most recent record for each player
    match_df = match_df.sort_values('match_date').groupby('player_id').tail(1)
    
    return match_df

def select_best_team(
    players: List[Dict],
    budget: int = 100,
    verbose: bool = False
) -> tuple:
    """
    Select optimal fantasy team using PuLP optimization.
    
    Args:
        players: List of player dicts with predicted_fp, credits, role, team
        budget: Maximum credits allowed
        verbose: Print optimization details
    
    Returns:
        Tuple of (selected_team_list, optimization_info_dict)
    """
    from pulp import LpMaximize, LpProblem, LpVariable, lpSum, LpStatus
    
    # Role constraints (min, max)
    role_limits = {
        'WK': (1, 4),
        'BAT': (3, 6),
        'AR': (1, 4),
        'BOWL': (3, 6)
    }
    
    team_size = 11
    max_from_one_team = 7
    
    if verbose:
        print(f"\n{'='*80}")
        print("FANTASY TEAM OPTIMIZATION")
        print(f"{'='*80}\n")
        print(f"Total players available: {len(players)}\n")
    
    # Create optimization problem
    prob = LpProblem("Fantasy_Team_Selection", LpMaximize)
    
    # Decision variables: 1 if player selected, 0 otherwise
    player_vars = [
        LpVariable(f"player_{i}", cat='Binary') 
        for i in range(len(players))
    ]
    
    # Objective: Maximize total fantasy points
    prob += lpSum([
        players[i]['predicted_fp'] * player_vars[i] 
        for i in range(len(players))
    ])
    
    # Constraint 1: Exactly team_size players
    prob += lpSum(player_vars) == team_size, "Team_Size"
    
    # Constraint 2: Budget limit
    prob += lpSum([
        players[i]['credits'] * player_vars[i] 
        for i in range(len(players))
    ]) <= budget, "Budget_Limit"
    
    # Constraint 3: Role limits
    for role, (min_count, max_count) in role_limits.items():
        role_players = [i for i, p in enumerate(players) if p['role'] == role]
        if role_players:
            prob += lpSum([player_vars[i] for i in role_players]) >= min_count, f"Min_{role}"
            prob += lpSum([player_vars[i] for i in role_players]) <= max_count, f"Max_{role}"
    
    # Constraint 4: Max players from one team
    teams = set(p['team'] for p in players)
    for team in teams:
        team_players = [i for i, p in enumerate(players) if p['team'] == team]
        if team_players:
            prob += lpSum([player_vars[i] for i in team_players]) <= max_from_one_team, f"Max_from_{team}"
    
    if verbose:
        print("Constraints added:")
        print(f"  • Team size: {team_size} players")
        print(f"  • Budget: ≤ {budget} credits")
        print(f"  • Role limits: {role_limits}")
        print(f"  • Max from one team: {max_from_one_team}\n")
        print("Solving optimization problem...\n")
    
    # Solve
    prob.solve()
    
    # Extract results
    status = LpStatus[prob.status]
    
    if status == 'Optimal':
        selected_indices = [i for i in range(len(players)) if player_vars[i].varValue == 1]
        selected_team = [players[i] for i in selected_indices]
        
        # Calculate statistics
        total_fp = sum(p['predicted_fp'] for p in selected_team)
        total_credits = sum(p['credits'] for p in selected_team)
        
        role_dist = {}
        for role in role_limits.keys():
            role_dist[role] = sum(1 for p in selected_team if p['role'] == role)
        
        team_dist = {}
        for team in teams:
            count = sum(1 for p in selected_team if p['team'] == team)
            if count > 0:
                team_dist[team] = count
        
        opt_info = {
            'status': status,
            'total_fantasy_points': round(total_fp, 2),
            'total_credits': round(total_credits, 2),
            'credits_remaining': round(budget - total_credits, 2),
            'role_distribution': role_dist,
            'team_distribution': team_dist
        }
        
        if verbose:
            print(f"✓ OPTIMIZATION SUCCESSFUL\n")
            print(f"{'-'*80}")
            print("SELECTED TEAM SUMMARY")
            print(f"{'-'*80}")
            print(f"Expected Fantasy Points: {total_fp:.2f}")
            print(f"Total Credits Used: {total_credits:.1f} / {budget}")
            print(f"Credits Remaining: {budget - total_credits:.1f}\n")
            
            print("Role Distribution:")
            for role, count in role_dist.items():
                min_r, max_r = role_limits[role]
                print(f"  • {role}: {count} (allowed: {min_r}-{max_r})")
            
            print(f"\nTeam Distribution:")
            for team, count in team_dist.items():
                print(f"  • {team}: {count} players")
        
        return selected_team, opt_info
    
    else:
        if verbose:
            print(f"❌ OPTIMIZATION FAILED: {status}")
        return None, {'status': status, 'error': 'Optimization failed'}

@app.post("/recommend_team")
async def recommend_team(file: UploadFile = File(...)):
    """
    Main endpoint: Upload match JSON and get team recommendation.
    
    Expected JSON format:
    {
        "team1": "Mumbai Indians",
        "team2": "Chennai Super Kings",
        "match_date": "2024-04-15" (optional)
    }
    
    Returns:
    {
        "success": true,
        "team": [...],
        "optimization_info": {...},
        "match_info": {...}
    }
    """
    try:
        # Read and parse uploaded file
        contents = await file.read()
        match_data = json.loads(contents)
        
        # Validate required fields
        if 'team1' not in match_data or 'team2' not in match_data:
            raise HTTPException(
                status_code=400,
                detail="Missing required fields: 'team1' and 'team2'"
            )
        
        team1 = match_data['team1']
        team2 = match_data['team2']
        match_date = match_data.get('match_date', None)
        
        # Prepare match data
        match_df = prepare_match_data(DATA, team1, team2, match_date)
        
        if len(match_df) == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No players found for teams: {team1} and {team2}"
            )
        
        # Generate predictions for all players
        shift = MODEL_INFO['shift_value']
        players = []
        
        for idx, row in match_df.iterrows():
            features = row[FEATURE_COLS].values
            log_pred = MODEL.predict(features.reshape(1, -1))[0]
            predicted_fp = max(0, np.expm1(log_pred) - shift)
            
            player = {
                'player_id': str(row['player_id']),
                'player_name': str(row['player_name']),
                'predicted_fp': float(predicted_fp),
                'credits': float(row['credit']),
                'role': str(row['role']),
                'team': str(row['team'])
            }
            players.append(player)
        
        # Select optimal team
        selected_team, opt_info = select_best_team(players, budget=100, verbose=True)
        
        if selected_team is None:
            raise HTTPException(
                status_code=500,
                detail=f"Optimization failed: {opt_info.get('error', 'Unknown error')}"
            )
        
        # Sort team by predicted points (descending)
        selected_team.sort(key=lambda x: x['predicted_fp'], reverse=True)
        
        # Build response
        response = {
            'success': True,
            'match_info': {
                'team1': team1,
                'team2': team2,
                'match_date': match_date,
                'total_players_available': len(players)
            },
            'team': selected_team,
            'optimization_info': opt_info
        }
        
        return JSONResponse(content=response)
    
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON format"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    print("Starting IPL Fantasy Team Recommender API...")
    print("API will be available at: http://localhost:8000")
    print("Documentation at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
