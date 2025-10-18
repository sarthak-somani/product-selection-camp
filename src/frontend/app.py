"""
Streamlit Frontend for IPL Fantasy Team Recommender
Interactive UI for uploading match details and viewing team recommendations
"""

import streamlit as st
import pandas as pd
import numpy as np
import json
import sys
from pathlib import Path
import pickle
import matplotlib.pyplot as plt

# Add project root and backend to Python path
project_root = Path(__file__).parent.parent.parent
backend_dir = project_root / "src" / "backend"

# Ensure backend is importable
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

# Import explainability module
from explainability import PlayerExplainer

# Page configuration
st.set_page_config(
    page_title="IPL Fantasy Team Recommender",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .player-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin-bottom: 0.5rem;
    }
    .role-badge {
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .wk-badge { background-color: #4CAF50; color: white; }
    .bat-badge { background-color: #2196F3; color: white; }
    .ar-badge { background-color: #FF9800; color: white; }
    .bowl-badge { background-color: #F44336; color: white; }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'team_data' not in st.session_state:
    st.session_state.team_data = None
if 'opt_info' not in st.session_state:
    st.session_state.opt_info = None
if 'match_info' not in st.session_state:
    st.session_state.match_info = None
if 'explainer' not in st.session_state:
    st.session_state.explainer = None

@st.cache_resource
def load_model_and_explainer():
    """Load model and initialize explainer (cached)"""
    try:
        project_root = Path(__file__).parent.parent.parent
        
        # Load model
        model_path = project_root / "model_artifacts" / "ProductUI_Model_Improved.pkl"
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        
        # Load model info
        model_info_path = project_root / "model_artifacts" / "model_info.json"
        with open(model_info_path, 'r') as f:
            model_info = json.load(f)
            feature_names = model_info['feature_names']
        
        # Load improvement info
        improvement_info_path = project_root / "model_artifacts" / "model_improvement_info.json"
        with open(improvement_info_path, 'r') as f:
            improvement_info = json.load(f)
            shift_value = improvement_info['shift_value']
        
        # Load background data for SHAP
        data_path = project_root / "outputs" / "final_modeling_data_corrected.csv"
        background_data = pd.read_csv(data_path)
        
        # Create explainer
        explainer = PlayerExplainer(model, feature_names, shift_value)
        explainer.fit_explainer(background_data[feature_names], max_samples=100)
        
        return model, explainer, background_data, feature_names, shift_value
    
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None, None, None, None, None

def get_role_badge_html(role: str) -> str:
    """Generate HTML for role badge"""
    role_classes = {
        'WK': 'wk-badge',
        'BAT': 'bat-badge',
        'AR': 'ar-badge',
        'BOWL': 'bowl-badge'
    }
    role_names = {
        'WK': 'Wicket-Keeper',
        'BAT': 'Batsman',
        'AR': 'All-Rounder',
        'BOWL': 'Bowler'
    }
    
    badge_class = role_classes.get(role, 'role-badge')
    role_name = role_names.get(role, role)
    
    return f'<span class="role-badge {badge_class}">{role_name}</span>'

def recommend_team(team1: str, team2: str, match_date: str = None):
    """Get team recommendation using backend logic"""
    try:
        # Load model and data
        model, explainer, data, feature_names, shift_value = load_model_and_explainer()
        
        if model is None:
            st.error("Failed to load model and data")
            return None, None, None
        
        # Prepare match data
        match_df = data[data['team'].isin([team1, team2])].copy()
        
        if match_date:
            match_df = match_df[match_df['match_date'] <= match_date]
        
        match_df = match_df.sort_values('match_date').groupby('player_id').tail(1)
        
        if len(match_df) == 0:
            st.error(f"No players found for teams: {team1} and {team2}")
            return None, None, None
        
        # Generate predictions
        players = []
        for idx, row in match_df.iterrows():
            features = row[feature_names].values
            log_pred = model.predict(features.reshape(1, -1))[0]
            predicted_fp = max(0, np.expm1(log_pred) - shift_value)
            
            player = {
                'player_id': str(row['player_id']),
                'player_name': str(row['player_name']),
                'predicted_fp': float(predicted_fp),
                'credits': float(row['credit']),
                'role': str(row['role']),
                'team': str(row['team']),
                'features': features
            }
            players.append(player)
        
        # Import optimization logic
        from main import select_best_team
        
        # Select optimal team
        selected_team, opt_info = select_best_team(players, budget=100, verbose=False)
        
        if selected_team is None:
            st.error("Optimization failed")
            return None, None, None
        
        # Sort by predicted points
        selected_team.sort(key=lambda x: x['predicted_fp'], reverse=True)
        
        match_info = {
            'team1': team1,
            'team2': team2,
            'match_date': match_date,
            'total_players_available': len(players)
        }
        
        return selected_team, opt_info, match_info
    
    except Exception as e:
        st.error(f"Error in recommendation: {e}")
        import traceback
        st.error(traceback.format_exc())
        return None, None, None

def main():
    """Main application"""
    
    # Header
    st.markdown('<h1 class="main-header">🏏 IPL Fantasy Team Recommender</h1>', unsafe_allow_html=True)
    st.markdown("### Powered by Machine Learning & Optimization")
    
    st.markdown("---")
    
    # Sidebar - Input Section
    with st.sidebar:
        st.header("⚙️ Match Configuration")
        st.markdown("Select the teams playing in the match:")
        
        # Team selection
        teams = [
            "Mumbai Indians",
            "Chennai Super Kings",
            "Royal Challengers Bangalore",
            "Kolkata Knight Riders",
            "Delhi Capitals",
            "Sunrisers Hyderabad",
            "Rajasthan Royals",
            "Punjab Kings"
        ]
        
        team1 = st.selectbox("Team 1", teams, index=0)
        team2 = st.selectbox("Team 2", teams, index=1)
        
        st.markdown("---")
        
        # Optional match date
        use_date = st.checkbox("Specify match date (optional)")
        match_date = None
        if use_date:
            match_date = st.date_input("Match Date").strftime("%Y-%m-%d")
        
        st.markdown("---")
        
        # Recommend button
        if st.button("🎯 Get Optimal Team", type="primary", use_container_width=True):
            if team1 == team2:
                st.error("Please select different teams!")
            else:
                with st.spinner("🔍 Analyzing players and optimizing team..."):
                    team_data, opt_info, match_info = recommend_team(team1, team2, match_date)
                    
                    if team_data:
                        st.session_state.team_data = team_data
                        st.session_state.opt_info = opt_info
                        st.session_state.match_info = match_info
                        st.success("✅ Team recommendation ready!")
                    else:
                        st.error("Failed to generate recommendation")
        
        st.markdown("---")
        st.markdown("### 📊 About")
        st.markdown("""
        This app uses:
        - **LightGBM** for fantasy point prediction
        - **PuLP** for team optimization
        - **SHAP** for explainability
        
        Model MAE: **23.96** points
        """)
    
    # Main content area
    if st.session_state.team_data is not None:
        team_data = st.session_state.team_data
        opt_info = st.session_state.opt_info
        match_info = st.session_state.match_info
        
        # Match info header
        st.markdown(f"""
        ### 📍 Match: **{match_info['team1']}** vs **{match_info['team2']}**
        """)
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Expected Fantasy Points",
                f"{opt_info['total_fantasy_points']:.1f}",
                help="Total predicted fantasy points for the selected XI"
            )
        
        with col2:
            st.metric(
                "Credits Used",
                f"{opt_info['total_credits']:.1f} / 100",
                help="Total credits used out of 100"
            )
        
        with col3:
            st.metric(
                "Credits Remaining",
                f"{opt_info['credits_remaining']:.1f}",
                help="Unused credits"
            )
        
        with col4:
            team_split = list(opt_info['team_distribution'].values())
            split_text = f"{team_split[0]}-{team_split[1]}" if len(team_split) == 2 else "N/A"
            st.metric(
                "Team Split",
                split_text,
                help="Distribution of players between teams"
            )
        
        st.markdown("---")
        
        # Role distribution
        st.markdown("### 🎯 Role Distribution")
        role_cols = st.columns(4)
        
        role_info = {
            'WK': ('🧤', 'Wicket-Keepers', (1, 4)),
            'BAT': ('🏏', 'Batsmen', (3, 6)),
            'AR': ('⭐', 'All-Rounders', (1, 4)),
            'BOWL': ('⚡', 'Bowlers', (3, 6))
        }
        
        for i, (role, (emoji, name, limits)) in enumerate(role_info.items()):
            with role_cols[i]:
                count = opt_info['role_distribution'].get(role, 0)
                st.markdown(f"""
                <div class="metric-card">
                    <h4>{emoji} {name}</h4>
                    <h2>{count}</h2>
                    <small>Allowed: {limits[0]}-{limits[1]}</small>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Selected Team Table
        st.markdown("### 🏆 Recommended Playing XI")
        
        team_df = pd.DataFrame(team_data)
        
        # Display team table
        display_df = team_df[['player_name', 'team', 'role', 'predicted_fp', 'credits']].copy()
        display_df.columns = ['Player', 'Team', 'Role', 'Predicted Points', 'Credits']
        display_df['Predicted Points'] = display_df['Predicted Points'].round(2)
        display_df.index = range(1, len(display_df) + 1)
        
        st.dataframe(
            display_df,
            use_container_width=True,
            height=400
        )
        
        st.markdown("---")
        
        # Explainability Section
        st.markdown("### 🔍 Why These Players? (AI Explanation)")
        st.markdown("Click on a player to see why they were selected:")
        
        # Player selection for explanation
        player_names = [p['player_name'] for p in team_data]
        selected_player_name = st.selectbox("Select a player:", player_names)
        
        if selected_player_name:
            # Find player data
            player_data = next(p for p in team_data if p['player_name'] == selected_player_name)
            
            try:
                # Load explainer
                _, explainer, _, _, _ = load_model_and_explainer()
                
                if explainer:
                    # Generate explanation
                    explanation = explainer.explain_player(
                        player_data['features'],
                        player_data['player_name'],
                        top_n=10
                    )
                    
                    # Display explanation text
                    st.markdown(explainer.generate_explanation_text(explanation))
                    
                    # Display feature importance chart
                    st.markdown("#### Feature Importance Chart")
                    fig = explainer.plot_feature_importance(explanation, figsize=(10, 6))
                    st.pyplot(fig)
                    plt.close()
                
            except Exception as e:
                st.error(f"Could not generate explanation: {e}")
        
        # Download option
        st.markdown("---")
        st.markdown("### 💾 Export Team")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV download
            csv = display_df.to_csv(index=False)
            st.download_button(
                label="📥 Download as CSV",
                data=csv,
                file_name=f"fantasy_team_{match_info['team1']}_vs_{match_info['team2']}.csv",
                mime="text/csv"
            )
        
        with col2:
            # JSON download - need to convert numpy arrays to lists
            export_data = {
                'match_info': match_info,
                'team': [{k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in player.items() if k != 'features'} for player in team_data],
                'optimization_info': opt_info
            }
            json_str = json.dumps(export_data, indent=2)
            st.download_button(
                label="📥 Download as JSON",
                data=json_str,
                file_name=f"fantasy_team_{match_info['team1']}_vs_{match_info['team2']}.json",
                mime="application/json"
            )
    
    else:
        # Welcome screen
        st.markdown("""
        ## 👋 Welcome!
        
        This application helps you build the optimal IPL fantasy cricket team using:
        
        1. **Machine Learning**: Predicts fantasy points for each player
        2. **Optimization**: Selects the best 11 players under constraints
        3. **Explainability**: Shows why each player was selected
        
        ### How to use:
        1. Select the two teams from the sidebar
        2. Optionally specify a match date
        3. Click "Get Optimal Team"
        4. View your recommended XI with explanations
        
        ### Constraints:
        - **11 players** total
        - **Max 100 credits**
        - **Role limits**: WK (1-4), BAT (3-6), AR (1-4), BOWL (3-6)
        - **Max 7 players** from one team
        
        👈 Get started by selecting teams in the sidebar!
        """)
        
        # Show sample visualization
        st.markdown("---")
        st.markdown("### 📊 Sample Team Distribution")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Sample role distribution pie chart
            fig1, ax1 = plt.subplots(figsize=(8, 6))
            roles = ['WK', 'BAT', 'AR', 'BOWL']
            counts = [2, 5, 1, 3]
            colors = ['#4CAF50', '#2196F3', '#FF9800', '#F44336']
            
            ax1.pie(counts, labels=roles, autopct='%1.0f%%', colors=colors, startangle=90)
            ax1.set_title('Sample Role Distribution', fontsize=14, fontweight='bold')
            st.pyplot(fig1)
            plt.close()
        
        with col2:
            # Sample team split
            fig2, ax2 = plt.subplots(figsize=(8, 6))
            teams = ['Team A', 'Team B']
            counts = [6, 5]
            colors = ['#1f77b4', '#ff7f0e']
            
            ax2.bar(teams, counts, color=colors, alpha=0.7)
            ax2.set_ylabel('Number of Players', fontsize=12)
            ax2.set_title('Sample Team Split', fontsize=14, fontweight='bold')
            ax2.set_ylim(0, 8)
            ax2.axhline(y=7, color='red', linestyle='--', label='Max Limit (7)')
            ax2.legend()
            ax2.grid(axis='y', alpha=0.3)
            st.pyplot(fig2)
            plt.close()

if __name__ == "__main__":
    main()
