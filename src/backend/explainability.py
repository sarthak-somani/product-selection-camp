"""
SHAP Explainability Module
Generates feature attribution explanations for player selections
"""

import numpy as np
import pandas as pd
import shap
import matplotlib.pyplot as plt
from typing import Dict, List, Optional
import pickle
import json
from pathlib import Path

class PlayerExplainer:
    """Generate SHAP explanations for player fantasy point predictions"""
    
    def __init__(self, model, feature_names: List[str], shift_value: float = 7.0):
        """
        Initialize explainer with model and feature names.
        
        Args:
            model: Trained LightGBM model
            feature_names: List of feature column names
            shift_value: Shift value used in log transformation
        """
        self.model = model
        self.feature_names = feature_names
        self.shift_value = shift_value
        self.explainer = None
        
    def fit_explainer(self, background_data: pd.DataFrame, max_samples: int = 100):
        """
        Initialize SHAP explainer with background data.
        
        Args:
            background_data: DataFrame with feature columns for background
            max_samples: Maximum samples for background (for speed)
        """
        # Sample background data if too large
        if len(background_data) > max_samples:
            background_sample = background_data.sample(n=max_samples, random_state=42)
        else:
            background_sample = background_data
        
        # Initialize TreeExplainer (fast for tree-based models)
        self.explainer = shap.TreeExplainer(self.model, background_sample)
        
    def explain_player(
        self,
        player_features: np.ndarray,
        player_name: str,
        top_n: int = 10
    ) -> Dict:
        """
        Generate SHAP explanation for a single player.
        
        Args:
            player_features: Array of feature values for the player
            player_name: Name of the player
            top_n: Number of top features to return
        
        Returns:
            Dict with explanation data
        """
        if self.explainer is None:
            raise ValueError("Explainer not fitted. Call fit_explainer() first.")
        
        # Get SHAP values
        shap_values = self.explainer.shap_values(player_features.reshape(1, -1))
        
        # Handle multi-output (take first output if needed)
        if isinstance(shap_values, list):
            shap_values = shap_values[0]
        
        shap_values = shap_values.flatten()
        
        # Get base value (average prediction)
        base_value = self.explainer.expected_value
        if isinstance(base_value, (list, np.ndarray)):
            base_value = base_value[0]
        
        # Create feature importance dataframe
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'value': player_features.flatten(),
            'shap_value': shap_values,
            'abs_shap': np.abs(shap_values)
        })
        
        # Sort by absolute SHAP value
        feature_importance = feature_importance.sort_values('abs_shap', ascending=False)
        
        # Get top features
        top_features = feature_importance.head(top_n)
        
        # Calculate prediction
        log_pred = base_value + shap_values.sum()
        predicted_fp = max(0, np.expm1(log_pred) - self.shift_value)
        
        explanation = {
            'player_name': player_name,
            'predicted_fp': float(predicted_fp),
            'base_value': float(base_value),
            'top_features': top_features[['feature', 'value', 'shap_value']].to_dict('records'),
            'feature_importance_summary': {
                'positive_impact': top_features[top_features['shap_value'] > 0]['feature'].tolist()[:5],
                'negative_impact': top_features[top_features['shap_value'] < 0]['feature'].tolist()[:5]
            }
        }
        
        return explanation
    
    def generate_explanation_text(self, explanation: Dict) -> str:
        """
        Generate human-readable explanation text.
        
        Args:
            explanation: Explanation dict from explain_player()
        
        Returns:
            Formatted explanation string
        """
        text = f"**Why {explanation['player_name']} was selected:**\n\n"
        
        top_features = explanation['top_features'][:5]
        
        for i, feat in enumerate(top_features, 1):
            feature_name = feat['feature']
            shap_val = feat['shap_value']
            value = feat['value']
            
            # Format feature name nicely
            feature_display = feature_name.replace('_', ' ').title()
            
            impact = "increases" if shap_val > 0 else "decreases"
            
            text += f"{i}. **{feature_display}** ({value:.2f}): {impact} prediction by {abs(shap_val):.2f} points\n"
        
        return text
    
    def plot_feature_importance(
        self,
        explanation: Dict,
        save_path: Optional[str] = None,
        figsize: tuple = (10, 6)
    ):
        """
        Create bar plot of top feature importances.
        
        Args:
            explanation: Explanation dict from explain_player()
            save_path: Optional path to save figure
            figsize: Figure size tuple
        """
        top_features = pd.DataFrame(explanation['top_features'][:10])
        
        fig, ax = plt.subplots(figsize=figsize)
        
        colors = ['green' if x > 0 else 'red' for x in top_features['shap_value']]
        
        ax.barh(
            range(len(top_features)),
            top_features['shap_value'],
            color=colors,
            alpha=0.7
        )
        
        ax.set_yticks(range(len(top_features)))
        ax.set_yticklabels(top_features['feature'].str.replace('_', ' ').str.title())
        ax.set_xlabel('SHAP Value (Impact on Prediction)', fontsize=12)
        ax.set_title(
            f"Feature Importance for {explanation['player_name']}",
            fontsize=14,
            fontweight='bold'
        )
        
        ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        return fig

def load_explainer_from_artifacts(
    model_path: str,
    model_info_path: str,
    improvement_info_path: str,
    background_data: pd.DataFrame,
    max_samples: int = 100
) -> PlayerExplainer:
    """
    Load explainer from saved model artifacts.
    
    Args:
        model_path: Path to saved model pickle
        model_info_path: Path to model_info.json
        improvement_info_path: Path to model_improvement_info.json
        background_data: DataFrame for background (with feature columns)
        max_samples: Max samples for background
    
    Returns:
        Fitted PlayerExplainer instance
    """
    # Load model
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    # Load feature names
    with open(model_info_path, 'r') as f:
        model_info = json.load(f)
        feature_names = model_info['feature_names']
    
    # Load shift value
    with open(improvement_info_path, 'r') as f:
        improvement_info = json.load(f)
        shift_value = improvement_info['shift_value']
    
    # Create and fit explainer
    explainer = PlayerExplainer(model, feature_names, shift_value)
    
    # Fit with background data
    background_features = background_data[feature_names]
    explainer.fit_explainer(background_features, max_samples)
    
    print(f"✓ Explainer loaded and fitted with {max_samples} background samples")
    
    return explainer
