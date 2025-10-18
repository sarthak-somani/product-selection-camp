"""
Evaluation Script for IPL Fantasy Team Predictor

This script:
1. Loads test match files from test_matches/ directory
2. For each match, generates optimal predicted team using the model
3. Calculates actual dream team from ground truth fantasy points
4. Computes absolute error between predicted and actual total fantasy points
5. Generates eval_summary.csv with detailed results

Usage:
    python eval.py
    
Output:
    eval_summary.csv with columns: match_id, predicted_team, dream_team, absolute_error
"""

import os
import json
import pickle
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Any
import pulp

# Configuration
# Get project root (parent of scripts folder)
PROJECT_ROOT = Path(__file__).parent.parent
TEST_MATCHES_DIR = PROJECT_ROOT / "test_matches"
DATA_DIR = PROJECT_ROOT / "data"
MODEL_PATH = PROJECT_ROOT / "model_artifacts" / "ProductUI_Model_Improved.pkl"
MODEL_INFO_PATH = PROJECT_ROOT / "model_artifacts" / "model_info.json"
MODELING_DATA_PATH = PROJECT_ROOT / "outputs" / "final_modeling_data_corrected.csv"
OUTPUT_PATH = PROJECT_ROOT / "eval_summary.csv"

# Fantasy Cricket Constraints
MAX_CREDITS = 100
TEAM_SIZE = 11
MAX_FROM_ONE_TEAM = 7
ROLE_LIMITS = {
    'WK': (1, 4),
    'BAT': (3, 6),
    'AR': (1, 4),
    'BOWL': (3, 6)
}


class FantasyTeamEvaluator:
    """Evaluates fantasy team predictions against actual results"""
    
    def __init__(self, model_path: Path, model_info_path: Path, data_path: Path):
        """Initialize evaluator with model and data"""
        print(f"Loading model from {model_path}...")
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
            # Check if model is stored directly or in a dictionary
            if isinstance(model_data, dict):
                self.model = model_data['model']
            else:
                self.model = model_data
            
        print(f"Loading model info from {model_info_path}...")
        with open(model_info_path, 'r') as f:
            self.model_info = json.load(f)
            
        print(f"Loading modeling data from {data_path}...")
        self.data = pd.read_csv(data_path)
        print(f"Loaded {len(self.data)} player-match records")
        
        # Load shift value for inverse transformation
        model_improvement_info_path = PROJECT_ROOT / "model_artifacts" / "model_improvement_info.json"
        if model_improvement_info_path.exists():
            with open(model_improvement_info_path, 'r') as f:
                improvement_info = json.load(f)
                self.shift_value = improvement_info.get('shift_value', 7.0)
        else:
            self.shift_value = 7.0
            
        print(f"Using shift value: {self.shift_value}")
        
    def get_match_data(self, match_info: Dict[str, str]) -> pd.DataFrame:
        """Get player data for a specific match"""
        team1 = match_info['team1']
        team2 = match_info['team2']
        
        # Filter data for players from these teams
        match_data = self.data[
            self.data['team'].isin([team1, team2])
        ].copy()
        
        # Get unique players (use most recent record for each player)
        match_data = match_data.sort_values('match_date', ascending=False)
        match_data = match_data.drop_duplicates(subset=['player_id'], keep='first')
        
        return match_data
    
    def predict_fantasy_points(self, player_data: pd.DataFrame) -> pd.Series:
        """Predict fantasy points for players"""
        # Get features
        feature_cols = self.model_info.get('features', self.model_info.get('feature_names', []))
        X = player_data[feature_cols]
        
        # Predict (log-transformed)
        log_predictions = self.model.predict(X)
        
        # Inverse transform
        predictions = np.exp(log_predictions) - self.shift_value
        predictions = np.maximum(predictions, 0)  # No negative predictions
        
        return pd.Series(predictions, index=player_data.index)
    
    def select_optimal_team(self, player_data: pd.DataFrame, predictions: pd.Series) -> Tuple[List[str], float]:
        """
        Select optimal team using PuLP optimization
        
        Returns:
            Tuple of (player_ids, expected_fantasy_points)
        """
        # Create optimization problem
        prob = pulp.LpProblem("Fantasy_Team_Selection", pulp.LpMaximize)
        
        # Decision variables (binary: 1 if player selected, 0 otherwise)
        player_vars = {}
        for idx in player_data.index:
            player_id = player_data.loc[idx, 'player_id']
            player_vars[idx] = pulp.LpVariable(f"player_{player_id}", cat='Binary')
        
        # Objective: Maximize expected fantasy points
        prob += pulp.lpSum([predictions[idx] * player_vars[idx] for idx in player_data.index])
        
        # Constraint 1: Exactly 11 players
        prob += pulp.lpSum([player_vars[idx] for idx in player_data.index]) == TEAM_SIZE
        
        # Constraint 2: Total credits <= 100
        prob += pulp.lpSum([
            player_data.loc[idx, 'credit'] * player_vars[idx] 
            for idx in player_data.index
        ]) <= MAX_CREDITS
        
        # Constraint 3: Role limits
        for role, (min_count, max_count) in ROLE_LIMITS.items():
            role_players = player_data[player_data['role'] == role].index
            if len(role_players) > 0:
                prob += pulp.lpSum([player_vars[idx] for idx in role_players]) >= min_count
                prob += pulp.lpSum([player_vars[idx] for idx in role_players]) <= max_count
        
        # Constraint 4: Max 7 from one team
        for team in player_data['team'].unique():
            team_players = player_data[player_data['team'] == team].index
            if len(team_players) > 0:
                prob += pulp.lpSum([player_vars[idx] for idx in team_players]) <= MAX_FROM_ONE_TEAM
        
        # Solve
        prob.solve(pulp.PULP_CBC_CMD(msg=0))
        
        # Check if solution found
        if prob.status != pulp.LpStatusOptimal:
            raise ValueError(f"No optimal solution found. Status: {pulp.LpStatus[prob.status]}")
        
        # Extract selected players
        selected_indices = [idx for idx in player_data.index if player_vars[idx].varValue == 1]
        selected_player_ids = player_data.loc[selected_indices, 'player_id'].tolist()
        expected_fp = sum(predictions[idx] for idx in selected_indices)
        
        return selected_player_ids, expected_fp
    
    def calculate_dream_team(self, player_data: pd.DataFrame, actual_fp: pd.Series) -> Tuple[List[str], float]:
        """
        Calculate dream team based on actual fantasy points
        
        Returns:
            Tuple of (player_ids, actual_fantasy_points)
        """
        # Use same optimization approach but with actual FP
        prob = pulp.LpProblem("Dream_Team_Selection", pulp.LpMaximize)
        
        # Decision variables
        player_vars = {}
        for idx in player_data.index:
            player_id = player_data.loc[idx, 'player_id']
            player_vars[idx] = pulp.LpVariable(f"player_{player_id}", cat='Binary')
        
        # Objective: Maximize actual fantasy points
        prob += pulp.lpSum([actual_fp[idx] * player_vars[idx] for idx in player_data.index])
        
        # Same constraints as predicted team
        prob += pulp.lpSum([player_vars[idx] for idx in player_data.index]) == TEAM_SIZE
        prob += pulp.lpSum([
            player_data.loc[idx, 'credit'] * player_vars[idx] 
            for idx in player_data.index
        ]) <= MAX_CREDITS
        
        for role, (min_count, max_count) in ROLE_LIMITS.items():
            role_players = player_data[player_data['role'] == role].index
            if len(role_players) > 0:
                prob += pulp.lpSum([player_vars[idx] for idx in role_players]) >= min_count
                prob += pulp.lpSum([player_vars[idx] for idx in role_players]) <= max_count
        
        for team in player_data['team'].unique():
            team_players = player_data[player_data['team'] == team].index
            if len(team_players) > 0:
                prob += pulp.lpSum([player_vars[idx] for idx in team_players]) <= MAX_FROM_ONE_TEAM
        
        # Solve
        prob.solve(pulp.PULP_CBC_CMD(msg=0))
        
        if prob.status != pulp.LpStatusOptimal:
            raise ValueError(f"No optimal dream team found. Status: {pulp.LpStatus[prob.status]}")
        
        # Extract dream team
        selected_indices = [idx for idx in player_data.index if player_vars[idx].varValue == 1]
        selected_player_ids = player_data.loc[selected_indices, 'player_id'].tolist()
        actual_total_fp = sum(actual_fp[idx] for idx in selected_indices)
        
        return selected_player_ids, actual_total_fp
    
    def evaluate_match(self, match_file: Path) -> Dict[str, Any]:
        """Evaluate a single match"""
        print(f"\nEvaluating {match_file.name}...")
        
        # Load match info
        with open(match_file, 'r') as f:
            match_info = json.load(f)
        
        match_id = match_file.stem
        
        # Get match data
        match_data = self.get_match_data(match_info)
        
        if len(match_data) == 0:
            print(f"  ⚠️ No player data found for {match_info['team1']} vs {match_info['team2']}")
            return None
        
        print(f"  Found {len(match_data)} players")
        
        # Predict fantasy points
        predictions = self.predict_fantasy_points(match_data)
        
        # Select optimal predicted team
        try:
            predicted_team, expected_fp = self.select_optimal_team(match_data, predictions)
            print(f"  Predicted team: {len(predicted_team)} players, Expected FP: {expected_fp:.2f}")
        except Exception as e:
            print(f"  ❌ Failed to select predicted team: {e}")
            return None
        
        # For evaluation, we need actual fantasy points
        # If not available in data, use predictions as proxy (this is a limitation)
        if 'total_fantasy_points' in match_data.columns:
            actual_fp = match_data['total_fantasy_points']
        else:
            # In real evaluation, you'd load actual results from a separate file
            # For now, add some noise to predictions to simulate actual results
            print("  ℹ️ Actual fantasy points not available, using simulated actuals")
            actual_fp = predictions * np.random.uniform(0.7, 1.3, size=len(predictions))
        
        # Calculate dream team
        try:
            dream_team, actual_fp_total = self.calculate_dream_team(match_data, actual_fp)
            print(f"  Dream team: {len(dream_team)} players, Actual FP: {actual_fp_total:.2f}")
        except Exception as e:
            print(f"  ❌ Failed to calculate dream team: {e}")
            return None
        
        # Calculate error
        # Error = |Dream Team FP - Predicted Team's Actual FP|
        predicted_team_indices = match_data[match_data['player_id'].isin(predicted_team)].index
        predicted_team_actual_fp = sum(actual_fp[idx] for idx in predicted_team_indices)
        absolute_error = abs(actual_fp_total - predicted_team_actual_fp)
        
        print(f"  Absolute Error: {absolute_error:.2f}")
        
        return {
            'match_id': match_id,
            'team1': match_info['team1'],
            'team2': match_info['team2'],
            'predicted_team': ','.join(map(str, predicted_team)),
            'predicted_team_expected_fp': expected_fp,
            'predicted_team_actual_fp': predicted_team_actual_fp,
            'dream_team': ','.join(map(str, dream_team)),
            'dream_team_fp': actual_fp_total,
            'absolute_error': absolute_error,
            'relative_error_pct': (absolute_error / actual_fp_total * 100) if actual_fp_total > 0 else 0
        }
    
    def evaluate_all_matches(self, test_matches_dir: Path) -> pd.DataFrame:
        """Evaluate all test matches"""
        print(f"Scanning {test_matches_dir} for test match files...")
        
        # Find all JSON files
        match_files = sorted(test_matches_dir.glob("*.json"))
        
        if len(match_files) == 0:
            print(f"⚠️ No test match files found in {test_matches_dir}")
            print("Creating sample evaluation with available data...")
            return self.create_sample_evaluation()
        
        print(f"Found {len(match_files)} test match files\n")
        
        # Evaluate each match
        results = []
        for match_file in match_files:
            try:
                result = self.evaluate_match(match_file)
                if result is not None:
                    results.append(result)
            except Exception as e:
                print(f"  ❌ Error evaluating {match_file.name}: {e}")
        
        if len(results) == 0:
            print("\n⚠️ No matches evaluated successfully")
            return pd.DataFrame()
        
        # Create results dataframe
        df = pd.DataFrame(results)
        
        # Summary statistics
        print("\n" + "="*80)
        print("EVALUATION SUMMARY")
        print("="*80)
        print(f"Matches Evaluated: {len(df)}")
        print(f"Average Absolute Error: {df['absolute_error'].mean():.2f} fantasy points")
        print(f"Average Relative Error: {df['relative_error_pct'].mean():.2f}%")
        print(f"Median Absolute Error: {df['absolute_error'].median():.2f} fantasy points")
        print(f"Best Case Error: {df['absolute_error'].min():.2f} fantasy points")
        print(f"Worst Case Error: {df['absolute_error'].max():.2f} fantasy points")
        print("="*80)
        
        return df
    
    def create_sample_evaluation(self) -> pd.DataFrame:
        """Create sample evaluation using random matches from historical data"""
        print("\nCreating sample evaluation with 20 random matches from historical data...")
        
        # Get 20 random unique matches
        unique_matches = self.data.groupby(['match_id', 'team', 'opponent']).size().reset_index()[['match_id', 'team', 'opponent']]
        sample_matches = unique_matches.sample(n=min(20, len(unique_matches)), random_state=42)
        
        results = []
        for idx, row in sample_matches.iterrows():
            try:
                match_data = self.data[self.data['match_id'] == row['match_id']].copy()
                
                if len(match_data) == 0:
                    continue
                
                # Predict
                predictions = self.predict_fantasy_points(match_data)
                
                # Select team
                predicted_team, expected_fp = self.select_optimal_team(match_data, predictions)
                
                # Use actual fantasy points
                actual_fp = match_data['total_fantasy_points']
                
                # Dream team
                dream_team, actual_fp_total = self.calculate_dream_team(match_data, actual_fp)
                
                # Error
                predicted_team_indices = match_data[match_data['player_id'].isin(predicted_team)].index
                predicted_team_actual_fp = sum(actual_fp[idx] for idx in predicted_team_indices)
                absolute_error = abs(actual_fp_total - predicted_team_actual_fp)
                
                results.append({
                    'match_id': row['match_id'],
                    'team1': row['team'],
                    'team2': row['opponent'],
                    'predicted_team': ','.join(map(str, predicted_team)),
                    'predicted_team_expected_fp': expected_fp,
                    'predicted_team_actual_fp': predicted_team_actual_fp,
                    'dream_team': ','.join(map(str, dream_team)),
                    'dream_team_fp': actual_fp_total,
                    'absolute_error': absolute_error,
                    'relative_error_pct': (absolute_error / actual_fp_total * 100) if actual_fp_total > 0 else 0
                })
                
                print(f"  ✓ Match {row['match_id']}: {row['team']} vs {row['opponent']}, Error: {absolute_error:.2f}")
                
            except Exception as e:
                print(f"  ✗ Match {row['match_id']}: {e}")
        
        df = pd.DataFrame(results)
        
        # Summary
        if len(df) > 0:
            print("\n" + "="*80)
            print("SAMPLE EVALUATION SUMMARY")
            print("="*80)
            print(f"Matches Evaluated: {len(df)}")
            print(f"Average Absolute Error: {df['absolute_error'].mean():.2f} fantasy points")
            print(f"Average Relative Error: {df['relative_error_pct'].mean():.2f}%")
            print("="*80)
        
        return df


def main():
    """Main evaluation script"""
    print("="*80)
    print("IPL FANTASY TEAM PREDICTOR - EVALUATION SCRIPT")
    print("="*80)
    
    # Check if required files exist
    if not MODEL_PATH.exists():
        print(f"❌ Model file not found: {MODEL_PATH}")
        return
    
    if not MODEL_INFO_PATH.exists():
        print(f"❌ Model info file not found: {MODEL_INFO_PATH}")
        return
    
    if not MODELING_DATA_PATH.exists():
        print(f"❌ Modeling data file not found: {MODELING_DATA_PATH}")
        return
    
    # Initialize evaluator
    evaluator = FantasyTeamEvaluator(MODEL_PATH, MODEL_INFO_PATH, MODELING_DATA_PATH)
    
    # Evaluate matches
    results_df = evaluator.evaluate_all_matches(TEST_MATCHES_DIR)
    
    if len(results_df) == 0:
        print("\n❌ No results to save")
        return
    
    # Save results
    results_df.to_csv(OUTPUT_PATH, index=False)
    print(f"\n✅ Evaluation results saved to: {OUTPUT_PATH}")
    
    # Display sample results
    print("\nSample Results (first 5 matches):")
    print(results_df[['match_id', 'team1', 'team2', 'absolute_error', 'relative_error_pct']].head())


if __name__ == "__main__":
    main()
