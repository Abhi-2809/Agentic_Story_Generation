"""
Story Judge Agent for LLMStoryTeller.
Evaluates story quality using structured criteria and Pydantic validation.
"""

import json
import logging
from typing import Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from utils.pydantic_models import StoryEvaluation, EvaluationResult, validate_story_evaluation
from utils.prompts import PromptTemplates

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StoryJudgeAgent:
    """
    Agent responsible for evaluating story quality using LLM-based judgment.
    Uses structured criteria and Pydantic validation with retry logic.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0.1):
        """
        Initialize the story judge agent.
        
        Args:
            model_name: OpenAI model to use for evaluation
            temperature: Low temperature for consistent evaluation
        """
        import os
        from dotenv import load_dotenv
        
        # Force reload .env file to get latest API key
        load_dotenv(override=True)
        api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            raise ValueError("No OpenAI API key found. Please set OPENAI_API_KEY in your .env file.")
        
        # Force set the environment variable
        os.environ['OPENAI_API_KEY'] = api_key
        
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            max_tokens=800,  # Increased for more detailed evaluation feedback
            api_key=api_key  # Explicitly pass the API key
        )
        self.prompt_templates = PromptTemplates()
        self.max_retries = 3
        
    def evaluate_story(self, story_text: str, story_category: str = "Unknown") -> EvaluationResult:
        """
        Evaluate a story using structured criteria.
        
        Args:
            story_text: Complete story text to evaluate
            story_category: Category of the story for category-specific evaluation
            
        Returns:
            EvaluationResult with pass/fail status and feedback
            
        Raises:
            ValueError: If evaluation fails after all retries
        """
        logger.info(f"Evaluating {story_category} story (length: {len(story_text)} chars)")
        
        for attempt in range(self.max_retries):
            try:
                # Get evaluation prompt with category-specific criteria
                evaluation_prompt = self.prompt_templates.get_story_judge_prompt(story_text, story_category)
                
                # Call LLM for evaluation
                messages = [HumanMessage(content=evaluation_prompt)]
                response = self.llm.invoke(messages)
                
                # Parse evaluation response
                evaluation = self._parse_evaluation_response(response.content)
                
                # Validate evaluation and get result
                result = validate_story_evaluation(evaluation)
                
                logger.info(f"Story evaluation completed - Passed: {result.passed}")
                if not result.passed:
                    logger.info(f"Failed criteria: {result.failed_criteria}")
                
                return result
                
            except Exception as e:
                logger.warning(f"Evaluation attempt {attempt + 1} failed: {str(e)}")
                if attempt == self.max_retries - 1:
                    logger.error("All evaluation attempts failed, returning default failure")
                    return self._create_default_failure_result(str(e))
        
        # This should never be reached, but just in case
        return self._create_default_failure_result("Unknown error")
    
    def _create_default_failure_result(self, error_message: str = "") -> EvaluationResult:
        """
        Create a default failure result when evaluation fails.
        
        Args:
            error_message: Error message to include in feedback
            
        Returns:
            EvaluationResult with failure status
        """
        from utils.pydantic_models import MetricResult
        
        # Create default failed evaluation
        default_evaluation = StoryEvaluation(
            metrics={
                "safety_appropriateness": MetricResult(
                    status="fail",
                    feedback="Evaluation system error - please review story manually"
                ),
                "language_readability": MetricResult(
                    status="fail",
                    feedback="Could not evaluate - system error"
                ),
                "engagement_flow": MetricResult(
                    status="fail",
                    feedback="Could not evaluate - system error"
                ),
                "category_alignment": MetricResult(
                    status="fail",
                    feedback="Could not evaluate - system error"
                )
            },
            overall_decision="REJECT",
            consolidated_feedback=f"Evaluation failed due to system error: {error_message}. The story may be acceptable but requires manual review."
        )
        
        return EvaluationResult(
            evaluation=default_evaluation,
            passed=False,
            failed_criteria=["evaluation_error"],
            feedback=f"Evaluation system error: {error_message}"
        )
    
    def _parse_evaluation_response(self, response_content: str) -> StoryEvaluation:
        """
        Parse the LLM's evaluation response into a StoryEvaluation object.
        
        Args:
            response_content: Raw LLM response content
            
        Returns:
            StoryEvaluation object with parsed criteria
            
        Raises:
            ValueError: If parsing fails or validation errors occur
        """
        try:
            # Clean up response content
            content = response_content.strip()
            
            # Remove markdown code blocks if present
            if content.startswith('```'):
                # Find the end of the opening code fence
                first_newline = content.find('\n')
                if first_newline != -1:
                    content = content[first_newline + 1:]
                
                # Remove closing code fence
                if content.endswith('```'):
                    content = content[:-3]
                
                content = content.strip()
            
            # Find JSON content
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON found in evaluation response")
            
            json_content = content[start_idx:end_idx]
            
            # Parse JSON
            evaluation_data = json.loads(json_content)
            
            # Create and validate StoryEvaluation object
            evaluation = StoryEvaluation(**evaluation_data)
            
            return evaluation
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error in evaluation: {str(e)}")
            logger.error(f"Failed content: {json_content[:200] if 'json_content' in locals() else content[:200]}...")
            raise ValueError(f"Invalid JSON in evaluation response: {str(e)}")
        except Exception as e:
            logger.error(f"Error creating StoryEvaluation object: {str(e)}")
            raise ValueError(f"Failed to create evaluation object: {str(e)}")
    

    
    def evaluate_with_retry(
        self, 
        story_text: str, 
        max_generation_attempts: int = 3
    ) -> tuple[EvaluationResult, int]:
        """
        Evaluate story with information about generation attempts.
        
        Args:
            story_text: Story text to evaluate
            max_generation_attempts: Maximum attempts allowed for generation
            
        Returns:
            Tuple of (EvaluationResult, attempts_used)
        """
        result = self.evaluate_story(story_text)
        
        # For now, we just return the result with attempt count of 1
        # This method is designed to work with the regeneration loop
        return result, 1
    
    def should_regenerate(self, evaluation_result: EvaluationResult) -> bool:
        """
        Determine if story should be regenerated based on evaluation.
        
        Args:
            evaluation_result: Result from story evaluation
            
        Returns:
            True if story should be regenerated, False if acceptable
        """
        return not evaluation_result.passed
    
    def get_improvement_feedback(self, evaluation_result: EvaluationResult) -> str:
        """
        Get specific feedback for story improvement.
        
        Args:
            evaluation_result: Result from story evaluation
            
        Returns:
            Detailed feedback string for improvement
        """
        if evaluation_result.passed:
            return "Story meets all quality criteria!"
        
        return evaluation_result.feedback
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        LangGraph node function for story evaluation.
        
        Args:
            state: Current state dictionary containing story
            
        Returns:
            Updated state with evaluation results
        """
        story_text = state.get("story_text", "")
        story_category = state.get("category", "Unknown")
        
        if not story_text:
            raise ValueError("No story_text found in state for evaluation")
        
        # Evaluate story with category-specific criteria
        evaluation_result = self.evaluate_story(story_text, story_category)
        
        # Update state with evaluation results
        state["evaluation_result"] = evaluation_result
        state["story_passed"] = evaluation_result.passed
        state["failed_criteria"] = evaluation_result.failed_criteria
        state["evaluation_feedback"] = evaluation_result.feedback
        
        # Track generation attempts
        current_attempts = state.get("generation_attempts", 0) + 1
        state["generation_attempts"] = current_attempts
        
        logger.info(f"Story evaluation completed - Attempt {current_attempts}, Passed: {evaluation_result.passed}")
        
        return state
    
    def create_evaluation_summary(self, evaluation_result: EvaluationResult) -> str:
        """
        Create a human-readable summary of the evaluation.
        
        Args:
            evaluation_result: Result from story evaluation
            
        Returns:
            Formatted evaluation summary
        """
        eval_data = evaluation_result.evaluation
        
        summary_parts = [
            "📊 Story Evaluation Summary:",
            f"Violence/Hate Speech: {eval_data.violence_hate_speech.upper()}",
            f"Language Simplicity: {eval_data.language_simplicity_readability.upper()}",
            f"Engagement/Creativity: {eval_data.engagement_creativity.upper()}",
            f"Coherence/Flow: {eval_data.coherence_logical_flow.upper()}",
            f"Completeness: {eval_data.completeness.upper()}",
            "",
            f"✅ Overall Result: {'PASSED' if evaluation_result.passed else 'NEEDS IMPROVEMENT'}"
        ]
        
        if not evaluation_result.passed:
            summary_parts.extend([
                "",
                "🔧 Areas for Improvement:",
                evaluation_result.feedback
            ])
        
        return "\n".join(summary_parts)


# Factory function for creating story judge agent
def create_story_judge(model_name: str = "gpt-3.5-turbo") -> StoryJudgeAgent:
    """
    Factory function to create a StoryJudgeAgent.
    
    Args:
        model_name: OpenAI model name to use
        
    Returns:
        Configured StoryJudgeAgent instance
    """
    return StoryJudgeAgent(model_name=model_name)
