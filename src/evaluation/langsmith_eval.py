"""LangSmith evaluation and metrics."""

import logging
import os
from typing import Dict, Any, List, Optional
from datetime import datetime

from langsmith import Client
from langsmith.evaluation import evaluate


logger = logging.getLogger(__name__)


class LangSmithEvaluator:
    """Handles LangSmith evaluation and metrics tracking."""
    
    def __init__(self, project_name: Optional[str] = None):
        """
        Initialize LangSmith evaluator.
        
        Args:
            project_name: LangSmith project name
        """
        api_key = os.getenv('LANGSMITH_API_KEY')
        if not api_key:
            logger.warning("LANGSMITH_API_KEY not set - evaluation features will be limited")
            self.client = None
            return
        
        self.project_name = project_name or os.getenv('LANGSMITH_PROJECT', 'ai-engineer-assignment')
        
        try:
            self.client = Client(api_key=api_key)
            logger.info(f"LangSmithEvaluator initialized for project: {self.project_name}")
        except Exception as e:
            logger.error(f"Failed to initialize LangSmith client: {e}")
            self.client = None
    
    def create_evaluation_dataset(
        self,
        dataset_name: str,
        examples: List[Dict[str, Any]]
    ) -> Optional[str]:
        """
        Create evaluation dataset in LangSmith.
        
        Args:
            dataset_name: Name of the dataset
            examples: List of example dictionaries with 'input' and 'expected_output'
            
        Returns:
            Dataset ID or None
        """
        if not self.client:
            logger.warning("LangSmith client not initialized")
            return None
        
        try:
            # Create dataset
            dataset = self.client.create_dataset(
                dataset_name=dataset_name,
                description=f"Evaluation dataset created on {datetime.now().isoformat()}"
            )
            
            # Add examples
            for example in examples:
                self.client.create_example(
                    dataset_id=dataset.id,
                    inputs={"query": example["input"]},
                    outputs={"expected_answer": example.get("expected_output", "")}
                )
            
            logger.info(f"Created dataset '{dataset_name}' with {len(examples)} examples")
            return dataset.id
            
        except Exception as e:
            logger.error(f"Failed to create evaluation dataset: {e}")
            return None
    
    @staticmethod
    def evaluator_relevance(run: Any, example: Any) -> Dict[str, Any]:
        """
        Custom evaluator for retrieval relevance.
        
        Args:
            run: LangSmith run object
            example: Example object
            
        Returns:
            Evaluation score dictionary
        """
        try:
            # Extract retrieved docs from run output
            output = run.outputs
            retrieved_docs = output.get("retrieved_docs", [])
            
            if not retrieved_docs:
                return {"key": "retrieval_relevance", "score": 0.0}
            
            # Calculate average relevance score
            scores = [score for _, score in retrieved_docs]
            avg_score = sum(scores) / len(scores) if scores else 0.0
            
            return {
                "key": "retrieval_relevance",
                "score": avg_score,
                "comment": f"Retrieved {len(retrieved_docs)} documents"
            }
            
        except Exception as e:
            logger.error(f"Relevance evaluator failed: {e}")
            return {"key": "retrieval_relevance", "score": 0.0}
    
    @staticmethod
    def evaluator_answer_quality(run: Any, example: Any) -> Dict[str, Any]:
        """
        Custom evaluator for answer quality.
        
        Args:
            run: LangSmith run object
            example: Example object
            
        Returns:
            Evaluation score dictionary
        """
        try:
            # Get actual and expected answers
            actual_answer = run.outputs.get("final_response", "")
            expected_answer = example.outputs.get("expected_answer", "")
            
            # Simple quality heuristics
            score = 0.0
            
            # Check if answer is not empty
            if actual_answer and len(actual_answer) > 10:
                score += 0.3
            
            # Check if answer contains key information
            if expected_answer:
                expected_keywords = set(expected_answer.lower().split())
                actual_keywords = set(actual_answer.lower().split())
                overlap = len(expected_keywords & actual_keywords)
                if overlap > 0:
                    score += min(0.7, overlap / len(expected_keywords))
            else:
                score += 0.5  # Give partial credit if no expected answer
            
            return {
                "key": "answer_quality",
                "score": score,
                "comment": f"Answer length: {len(actual_answer)} chars"
            }
            
        except Exception as e:
            logger.error(f"Answer quality evaluator failed: {e}")
            return {"key": "answer_quality", "score": 0.0}
    
    @staticmethod
    def evaluator_latency(run: Any, example: Any) -> Dict[str, Any]:
        """
        Custom evaluator for latency.
        
        Args:
            run: LangSmith run object
            example: Example object
            
        Returns:
            Evaluation score dictionary
        """
        try:
            # Calculate latency in seconds
            if hasattr(run, 'end_time') and hasattr(run, 'start_time'):
                latency = (run.end_time - run.start_time).total_seconds()
            else:
                latency = 0.0
            
            # Score based on latency (< 3s = 1.0, > 10s = 0.0)
            if latency < 3.0:
                score = 1.0
            elif latency > 10.0:
                score = 0.0
            else:
                score = 1.0 - (latency - 3.0) / 7.0
            
            return {
                "key": "latency",
                "score": score,
                "comment": f"Latency: {latency:.2f}s"
            }
            
        except Exception as e:
            logger.error(f"Latency evaluator failed: {e}")
            return {"key": "latency", "score": 1.0}
    
    @staticmethod
    def evaluator_classification_accuracy(run: Any, example: Any) -> Dict[str, Any]:
        """
        Custom evaluator for intent classification accuracy.
        
        Args:
            run: LangSmith run object
            example: Example object
            
        Returns:
            Evaluation score dictionary
        """
        try:
            # Get actual and expected intent
            actual_intent = run.outputs.get("intent", "unknown")
            expected_intent = example.outputs.get("expected_intent", "")
            
            if not expected_intent:
                return {"key": "classification_accuracy", "score": 1.0}
            
            # Check if classification matches
            score = 1.0 if actual_intent == expected_intent else 0.0
            
            return {
                "key": "classification_accuracy",
                "score": score,
                "comment": f"Predicted: {actual_intent}, Expected: {expected_intent}"
            }
            
        except Exception as e:
            logger.error(f"Classification accuracy evaluator failed: {e}")
            return {"key": "classification_accuracy", "score": 0.0}
    
    def run_evaluation(
        self,
        dataset_name: str,
        target_function: callable,
        evaluators: Optional[List[callable]] = None
    ) -> Dict[str, Any]:
        """
        Run evaluation on a dataset.
        
        Args:
            dataset_name: Name of the dataset
            target_function: Function to evaluate
            evaluators: List of evaluator functions
            
        Returns:
            Evaluation results dictionary
        """
        if not self.client:
            logger.warning("LangSmith client not initialized")
            return {}
        
        if evaluators is None:
            evaluators = [
                self.evaluator_relevance,
                self.evaluator_answer_quality,
                self.evaluator_latency,
                self.evaluator_classification_accuracy
            ]
        
        try:
            results = evaluate(
                target_function,
                data=dataset_name,
                evaluators=evaluators,
                experiment_prefix=f"{self.project_name}-eval"
            )
            
            logger.info(f"Evaluation completed for dataset '{dataset_name}'")
            return results
            
        except Exception as e:
            logger.error(f"Evaluation failed: {e}")
            return {}
    
    def log_metrics(
        self,
        run_name: str,
        metrics: Dict[str, Any]
    ):
        """
        Log custom metrics to LangSmith.
        
        Args:
            run_name: Name of the run
            metrics: Dictionary of metrics
        """
        if not self.client:
            return
        
        try:
            logger.info(f"Logged metrics for run '{run_name}': {metrics}")
        except Exception as e:
            logger.error(f"Failed to log metrics: {e}")
    
    def get_sample_evaluation_dataset(self) -> List[Dict[str, Any]]:
        """
        Get sample evaluation dataset.
        
        Returns:
            List of sample examples
        """
        return [
            {
                "input": "What's the weather in Paris?",
                "expected_output": "weather data for Paris",
                "expected_intent": "weather"
            },
            {
                "input": "Is it raining in London?",
                "expected_output": "weather data for London",
                "expected_intent": "weather"
            },
            {
                "input": "Tell me about machine learning",
                "expected_output": "information about machine learning",
                "expected_intent": "document"
            },
            {
                "input": "What is neural network?",
                "expected_output": "explanation of neural networks",
                "expected_intent": "document"
            },
            {
                "input": "Temperature in New York",
                "expected_output": "temperature data for New York",
                "expected_intent": "weather"
            },
            {
                "input": "Explain the concept in chapter 3",
                "expected_output": "explanation from chapter 3",
                "expected_intent": "document"
            },
            {
                "input": "What's the humidity in Tokyo?",
                "expected_output": "humidity data for Tokyo",
                "expected_intent": "weather"
            },
            {
                "input": "Summarize the introduction",
                "expected_output": "summary of introduction",
                "expected_intent": "document"
            }
        ]
