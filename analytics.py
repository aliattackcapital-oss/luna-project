#!/usr/bin/env python3
"""
Voice Call Analytics - Confusion Matrix and Visualization
Creates confusion matrix and plots visualization for voice assistant conversations.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix
from textblob import TextBlob


def categorize_sentiment(text: str) -> str:
    """
    Categorize text sentiment into Positive, Neutral, or Negative.
    
    Args:
        text: Text string to analyze
        
    Returns:
        Sentiment category: 'Positive', 'Neutral', or 'Negative'
    """
    if not text or not isinstance(text, str):
        return 'Neutral'
    
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    if polarity > 0.1:
        return 'Positive'
    elif polarity < -0.1:
        return 'Negative'
    else:
        return 'Neutral'


def create_confusion_matrix(user_transcript: str, assistant_transcript: str) -> tuple:
    """
    Create a confusion matrix comparing user and assistant sentiment categories.
    
    Args:
        user_transcript: User's speech transcript
        assistant_transcript: Assistant's speech transcript
        
    Returns:
        Tuple of (confusion_matrix, categories)
    """
    # Get sentiment categories
    user_sentiment = categorize_sentiment(user_transcript)
    assistant_sentiment = categorize_sentiment(assistant_transcript)
    
    # Map sentiments to indices
    categories = ['Positive', 'Neutral', 'Negative']
    sentiment_map = {'Positive': 0, 'Neutral': 1, 'Negative': 2}
    
    # Create true labels (user sentiment) and predicted labels (assistant sentiment)
    y_true = [sentiment_map.get(user_sentiment, 1)]
    y_pred = [sentiment_map.get(assistant_sentiment, 1)]
    
    # Generate confusion matrix
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1, 2])
    
    # Expand to full 3x3 matrix if needed
    if cm.shape != (3, 3):
        full_cm = np.zeros((3, 3), dtype=int)
        if len(y_true) > 0 and len(y_pred) > 0:
            true_idx = sentiment_map.get(user_sentiment, 1)
            pred_idx = sentiment_map.get(assistant_sentiment, 1)
            full_cm[true_idx, pred_idx] = 1
        cm = full_cm
    
    return cm, categories


def plot_confusion_matrix(cm: np.ndarray, categories: list, output_file: str = "confusion_matrix.png"):
    """
    Plot confusion matrix using matplotlib and seaborn.
    
    Args:
        cm: Confusion matrix as numpy array
        categories: List of category labels
        output_file: Filename to save the plot
    """
    try:
        # Set style
        try:
            plt.style.use('seaborn-v0_8-darkgrid')
        except:
            try:
                plt.style.use('seaborn-darkgrid')
            except:
                plt.style.use('default')
        
        # Create figure
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Plot confusion matrix
        sns.heatmap(
            cm,
            annot=True,
            fmt='d',
            cmap='Blues',
            xticklabels=categories,
            yticklabels=categories,
            ax=ax,
            cbar_kws={'label': 'Count'},
            linewidths=0.5,
            linecolor='gray'
        )
        
        # Customize plot
        ax.set_title('Sentiment Confusion Matrix\n(User Sentiment vs Assistant Sentiment)', 
                    fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Assistant Sentiment', fontsize=12, fontweight='bold')
        ax.set_ylabel('User Sentiment', fontsize=12, fontweight='bold')
        
        # Add text annotations
        ax.text(0.5, -0.15, 'Rows: User Sentiment | Columns: Assistant Sentiment', 
               transform=ax.transAxes, ha='center', fontsize=10, style='italic')
        
        plt.tight_layout()
        
        # Save plot
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Confusion matrix plot saved to: {output_file}")
        
        plt.close()
        
    except Exception as e:
        print(f"Error creating plot: {str(e)}")
        import traceback
        traceback.print_exc()


def plot_sentiment_comparison(user_transcript: str, assistant_transcript: str, output_file: str = "sentiment_graph.png"):
    """
    Plot a bar chart comparing user and assistant sentiment scores.
    
    Args:
        user_transcript: User's speech transcript
        assistant_transcript: Assistant's speech transcript
        output_file: Filename to save the plot
    """
    try:
        # Set style
        try:
            plt.style.use('seaborn-v0_8-darkgrid')
        except:
            try:
                plt.style.use('seaborn-darkgrid')
            except:
                plt.style.use('default')
        
        # Analyze sentiments
        user_blob = TextBlob(user_transcript) if user_transcript else TextBlob("")
        assistant_blob = TextBlob(assistant_transcript) if assistant_transcript else TextBlob("")
        
        user_polarity = user_blob.sentiment.polarity
        user_subjectivity = user_blob.sentiment.subjectivity
        assistant_polarity = assistant_blob.sentiment.polarity
        assistant_subjectivity = assistant_blob.sentiment.subjectivity
        
        # Create figure with subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        fig.suptitle('Sentiment Analysis Comparison', fontsize=16, fontweight='bold', y=1.02)
        
        # Plot 1: Polarity Comparison
        speakers = ['User', 'Assistant']
        polarities = [user_polarity, assistant_polarity]
        colors_polarity = ['#ff6b6b' if p < 0 else '#51cf66' if p > 0 else '#868e96' for p in polarities]
        
        bars1 = ax1.bar(speakers, polarities, color=colors_polarity, alpha=0.8, edgecolor='black', linewidth=1.5)
        ax1.set_title('Sentiment Polarity Comparison', fontsize=14, fontweight='bold', pad=15)
        ax1.set_ylabel('Polarity Score', fontsize=12, fontweight='bold')
        ax1.set_ylim([-1, 1])
        ax1.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        
        # Add value labels on bars
        for i, (bar, val) in enumerate(zip(bars1, polarities)):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + (0.05 if height >= 0 else -0.1),
                    f'{val:.3f}', ha='center', va='bottom' if height >= 0 else 'top', 
                    fontweight='bold', fontsize=11)
        
        # Add sentiment labels
        for i, (val, speaker) in enumerate(zip(polarities, speakers)):
            if val > 0.1:
                label = 'Positive'
            elif val < -0.1:
                label = 'Negative'
            else:
                label = 'Neutral'
            ax1.text(i, val + (0.1 if val >= 0 else -0.15), label, 
                    ha='center', fontsize=10, style='italic', color='gray')
        
        # Plot 2: Subjectivity Comparison
        subjectivities = [user_subjectivity, assistant_subjectivity]
        colors_subjectivity = ['#4dabf7', '#339af0']
        
        bars2 = ax2.bar(speakers, subjectivities, color=colors_subjectivity, alpha=0.8, 
                       edgecolor='black', linewidth=1.5)
        ax2.set_title('Subjectivity Comparison', fontsize=14, fontweight='bold', pad=15)
        ax2.set_ylabel('Subjectivity Score', fontsize=12, fontweight='bold')
        ax2.set_ylim([0, 1])
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        
        # Add value labels on bars
        for bar, val in zip(bars2, subjectivities):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                    f'{val:.3f}', ha='center', va='bottom', fontweight='bold', fontsize=11)
        
        plt.tight_layout()
        
        # Save plot
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Sentiment comparison graph saved to: {output_file}")
        
        plt.close()
        
    except Exception as e:
        print(f"Error creating sentiment graph: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """
    Main function to run the confusion matrix analysis and visualization.
    """
    # Example call data
    example_call = {
        "user_transcript": "Hello, I'm having trouble with my account. Can you help me reset my password? I've been trying for hours and nothing seems to work. This is really frustrating.",
        "assistant_transcript": "I understand your frustration, and I'm here to help you reset your password. Let me guide you through the process step by step. First, I'll need to verify your account information. Can you please provide your email address associated with the account? Once we verify that, I can send you a password reset link that will be valid for the next 24 hours."
    }
    
    # Extract transcripts
    user_transcript = example_call.get("user_transcript", "")
    assistant_transcript = example_call.get("assistant_transcript", "")
    
    if not user_transcript and not assistant_transcript:
        print("Error: No transcripts provided")
        return
    
    print("=" * 60)
    print("CONFUSION MATRIX ANALYSIS")
    print("=" * 60)
    print()
    
    # Analyze sentiments
    user_sentiment = categorize_sentiment(user_transcript)
    assistant_sentiment = categorize_sentiment(assistant_transcript)
    
    print(f"User Sentiment: {user_sentiment}")
    print(f"Assistant Sentiment: {assistant_sentiment}")
    print()
    
    # Create confusion matrix
    cm, categories = create_confusion_matrix(user_transcript, assistant_transcript)
    
    # Print confusion matrix to console
    print("Confusion Matrix:")
    print("=" * 60)
    print(f"Categories: {', '.join(categories)}")
    print()
    print("Matrix (User Sentiment → Assistant Sentiment):")
    print("        " + "  ".join([f"{cat:>10}" for cat in categories]))
    for i, cat in enumerate(categories):
        row_str = f"{cat:>8}  " + "  ".join([f"{int(cm[i, j]):>10}" for j in range(3)])
        print(row_str)
    print("=" * 60)
    print()
    
    # Create and save plots
    print("Generating visualizations...")
    plot_confusion_matrix(cm, categories, "confusion_matrix.png")
    plot_sentiment_comparison(user_transcript, assistant_transcript, "sentiment_graph.png")
    print()
    print("Analysis complete!")


if __name__ == "__main__":
    main()
