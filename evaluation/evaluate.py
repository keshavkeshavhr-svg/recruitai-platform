"""
Simple evaluation script to measure screening quality.

This would typically use a labeled dataset with known correct rankings.
For demonstration, this shows the evaluation framework structure.
"""

import json
from typing import List, Dict
from collections import Counter


class ScreeningEvaluator:
    """Evaluate screening system performance"""
    
    def __init__(self):
        self.metrics = {}
    
    def precision_at_k(
        self,
        predicted_ranking: List[str],
        relevant_candidates: List[str],
        k: int = 5
    ) -> float:
        """
        Calculate Precision@K.
        
        Precision@K = (# of relevant candidates in top-K) / K
        """
        if k == 0:
            return 0.0
        
        top_k = predicted_ranking[:k]
        relevant_in_top_k = len(set(top_k) & set(relevant_candidates))
        
        return relevant_in_top_k / k
    
    def recall_at_k(
        self,
        predicted_ranking: List[str],
        relevant_candidates: List[str],
        k: int = 5
    ) -> float:
        """
        Calculate Recall@K.
        
        Recall@K = (# of relevant candidates in top-K) / (total relevant candidates)
        """
        if not relevant_candidates:
            return 1.0
        
        top_k = predicted_ranking[:k]
        relevant_in_top_k = len(set(top_k) & set(relevant_candidates))
        
        return relevant_in_top_k / len(relevant_candidates)
    
    def ndcg_at_k(
        self,
        predicted_ranking: List[str],
        relevance_scores: Dict[str, float],
        k: int = 5
    ) -> float:
        """
        Calculate NDCG@K (Normalized Discounted Cumulative Gain).
        
        Measures ranking quality considering position.
        """
        def dcg(ranking, scores, k):
            dcg_sum = 0.0
            for i, candidate_id in enumerate(ranking[:k]):
                relevance = scores.get(candidate_id, 0.0)
                dcg_sum += relevance / (1 + i)  # Position discount
            return dcg_sum
        
        # Actual DCG
        actual_dcg = dcg(predicted_ranking, relevance_scores, k)
        
        # Ideal DCG (perfect ranking)
        ideal_ranking = sorted(
            relevance_scores.keys(),
            key=lambda x: relevance_scores[x],
            reverse=True
        )
        ideal_dcg = dcg(ideal_ranking, relevance_scores, k)
        
        if ideal_dcg == 0:
            return 0.0
        
        return actual_dcg / ideal_dcg
    
    def skill_match_accuracy(
        self,
        predicted_matches: List[Dict],
        ground_truth_matches: List[Dict]
    ) -> float:
        """
        Calculate skill matching accuracy.
        
        Measures how well the system identifies skill matches.
        """
        correct = 0
        total = len(ground_truth_matches)
        
        pred_dict = {m['skill']: m['match_level'] for m in predicted_matches}
        
        for gt in ground_truth_matches:
            skill = gt['skill']
            gt_level = gt['match_level']
            
            if skill in pred_dict and pred_dict[skill] == gt_level:
                correct += 1
        
        return correct / total if total > 0 else 0.0
    
    def evaluate_screening(
        self,
        predicted_ranking: List[str],
        ground_truth: Dict
    ) -> Dict:
        """
        Evaluate complete screening.
        
        Args:
            predicted_ranking: List of candidate IDs in predicted order
            ground_truth: Dictionary with:
                - relevant_candidates: List of candidate IDs that should be shortlisted
                - relevance_scores: Dict mapping candidate_id to relevance (0-1)
                - skill_matches: Ground truth skill matches
        
        Returns:
            Dictionary of evaluation metrics
        """
        relevant_candidates = ground_truth.get('relevant_candidates', [])
        relevance_scores = ground_truth.get('relevance_scores', {})
        
        metrics = {
            'precision@3': self.precision_at_k(predicted_ranking, relevant_candidates, k=3),
            'precision@5': self.precision_at_k(predicted_ranking, relevant_candidates, k=5),
            'recall@3': self.recall_at_k(predicted_ranking, relevant_candidates, k=3),
            'recall@5': self.recall_at_k(predicted_ranking, relevant_candidates, k=5),
            'ndcg@3': self.ndcg_at_k(predicted_ranking, relevance_scores, k=3),
            'ndcg@5': self.ndcg_at_k(predicted_ranking, relevance_scores, k=5),
        }
        
        return metrics
    
    def print_metrics(self, metrics: Dict):
        """Print evaluation metrics"""
        print("=" * 50)
        print("EVALUATION METRICS")
        print("=" * 50)
        
        for metric_name, value in metrics.items():
            print(f"{metric_name:.<30} {value:.4f}")
        
        print("=" * 50)


# Example usage
if __name__ == "__main__":
    evaluator = ScreeningEvaluator()
    
    # Example: predicted ranking
    predicted_ranking = ['candidate_1', 'candidate_2', 'candidate_3', 'candidate_4', 'candidate_5']
    
    # Example: ground truth (would come from labeled dataset)
    ground_truth = {
        'relevant_candidates': ['candidate_1', 'candidate_2', 'candidate_5'],
        'relevance_scores': {
            'candidate_1': 1.0,
            'candidate_2': 0.9,
            'candidate_3': 0.5,
            'candidate_4': 0.3,
            'candidate_5': 0.8
        }
    }
    
    # Evaluate
    metrics = evaluator.evaluate_screening(predicted_ranking, ground_truth)
    evaluator.print_metrics(metrics)
    
    print("\nExample metrics interpretation:")
    print(f"- Precision@5 = {metrics['precision@5']:.2%} of top-5 are relevant")
    print(f"- Recall@5 = {metrics['recall@5']:.2%} of relevant candidates in top-5")
    print(f"- NDCG@5 = {metrics['ndcg@5']:.2%} ranking quality (1.0 = perfect)")
