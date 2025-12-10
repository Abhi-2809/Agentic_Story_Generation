"""
LangGraph Workflow for LLMStoryTeller.
Orchestrates the multi-agent pipeline with iterative evaluation and regeneration.
"""

import logging
from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages  # Not needed for this implementation
from typing_extensions import TypedDict

from agents.category_classifier import create_category_classifier
from agents.story_generator import create_story_generator
from agents.story_judge import create_story_judge

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StorytellerState(TypedDict):
    """State schema for the storyteller workflow."""
    # Input and pre-processing
    user_prompt: str
    needs_idea_selection: bool
    selected_idea: Dict[str, Any]
    
    # Classification
    category: str
    category_confidence: float
    
    # Story generation (section-by-section)
    story: Any  # Story object
    story_text: str
    story_sections: List[Dict[str, Any]]
    current_section_index: int
    total_sections: int
    generation_attempts: int
    previous_story: str
    previous_story_object: Any  # Previous Story object for feedback loop
    
    # Evaluation
    evaluation_result: Any  # EvaluationResult object
    story_passed: bool
    failed_criteria: List[str]
    evaluation_feedback: str
    
    # Interactive features
    story_complete: bool
    followup_options: List[Dict[str, str]]
    user_followup_choice: str
    
    # Workflow control
    max_attempts: int
    current_attempt: int
    workflow_complete: bool
    error_message: str


class StorytellerWorkflow:
    """
    LangGraph workflow orchestrating the complete storytelling pipeline.
    Handles classification, generation, evaluation, and image creation with retry logic.
    """
    
    def __init__(
        self,
        classifier_model: str = "gpt-3.5-turbo",
        generator_model: str = "gpt-3.5-turbo",
        judge_model: str = "gpt-3.5-turbo",
        max_generation_attempts: int = 3
    ):
        """
        Initialize the storyteller workflow.
        
        Args:
            classifier_model: Model for category classification
            generator_model: Model for story generation
            judge_model: Model for story evaluation
            max_generation_attempts: Maximum story generation attempts
        """
        self.max_generation_attempts = max_generation_attempts
        
        # Initialize agents
        self.classifier = create_category_classifier(classifier_model)
        self.generator = create_story_generator(generator_model)
        self.judge = create_story_judge(judge_model)
        
        # Build workflow graph
        self.workflow = self._build_workflow()
        
        logger.info("StorytellerWorkflow initialized successfully")
    
    def _build_workflow(self) -> StateGraph:
        """
        Build the LangGraph workflow with nodes and edges.
        
        Returns:
            Configured StateGraph workflow
        """
        # Create workflow graph
        workflow = StateGraph(StorytellerState)
        
        # Add nodes
        workflow.add_node("classify_category", self._classify_category_node)
        workflow.add_node("generate_story", self._generate_story_node)
        workflow.add_node("evaluate_story", self._evaluate_story_node)
        workflow.add_node("complete_workflow", self._complete_workflow_node)
        
        # Set entry point
        workflow.set_entry_point("classify_category")
        
        # Add edges
        workflow.add_edge("classify_category", "generate_story")
        
        # Conditional edge after story generation to check for errors
        workflow.add_conditional_edges(
            "generate_story",
            self._check_story_generation_success,
            {
                "success": "evaluate_story",
                "failed": "complete_workflow"
            }
        )
        
        # Conditional edge for evaluation result
        workflow.add_conditional_edges(
            "evaluate_story",
            self._should_regenerate,
            {
                "regenerate": "generate_story",
                "proceed": "complete_workflow"
            }
        )
        
        workflow.add_edge("complete_workflow", END)
        
        return workflow.compile()
    
    def _classify_category_node(self, state: StorytellerState) -> StorytellerState:
        """Node for story category classification."""
        logger.info("Starting category classification")
        
        try:
            # Initialize state values
            state["generation_attempts"] = 0
            state["current_attempt"] = 1
            state["max_attempts"] = self.max_generation_attempts
            state["workflow_complete"] = False
            state["error_message"] = ""
            
            # Classify category
            result_state = self.classifier(dict(state))
            state.update(result_state)
            
            logger.info(f"Category classified as: {state['category']}")
            
        except Exception as e:
            logger.error(f"Error in category classification: {str(e)}")
            state["error_message"] = f"Category classification failed: {str(e)}"
            state["category_confidence"] = 0.5
        
        return state
    
    def _generate_story_node(self, state: StorytellerState) -> StorytellerState:
        """Node for story generation."""
        attempt = state.get("generation_attempts", 0) + 1
        logger.info(f"Starting story generation (attempt {attempt})")
        
        try:
            # Update attempt counter
            state["generation_attempts"] = attempt
            state["current_attempt"] = attempt
            
            # Store previous story if regenerating
            if attempt > 1 and "story_text" in state:
                state["previous_story"] = state["story_text"]
                # Also store the previous story object for JSON conversion
                if "story" in state and state["story"] is not None:
                    state["previous_story_object"] = state["story"]
            
            # Generate story
            result_state = self.generator(dict(state))
            state.update(result_state)
            
            logger.info(f"Story generated successfully: {state['story'].title}")
            
        except Exception as e:
            logger.error(f"Error in story generation: {str(e)}")
            state["error_message"] = f"Story generation failed: {str(e)}"
            state["workflow_complete"] = True  # Stop the workflow on failure
            state["story"] = None
            state["story_text"] = ""
        
        return state
    
    def _evaluate_story_node(self, state: StorytellerState) -> StorytellerState:
        """Node for story evaluation."""
        logger.info("Starting story evaluation")
        
        try:
            # Evaluate story
            result_state = self.judge(dict(state))
            state.update(result_state)
            
            logger.info(f"Story evaluation completed - Passed: {state['story_passed']}")
            
        except Exception as e:
            logger.error(f"Error in story evaluation: {str(e)}")
            state["error_message"] = f"Story evaluation failed: {str(e)}"
            # Default to failure to trigger regeneration or completion
            state["story_passed"] = False
            state["failed_criteria"] = ["evaluation_error"]
            state["evaluation_feedback"] = "Evaluation failed, but story may be acceptable"
        
        return state
    
    def _check_story_generation_success(self, state: StorytellerState) -> str:
        """
        Check if story generation was successful.
        
        Args:
            state: Current workflow state
            
        Returns:
            "success" if story was generated, "failed" if there was an error
        """
        # Check if there's an error message or no story
        if state.get("error_message") or not state.get("story") or not state.get("story_text"):
            logger.info("Story generation failed, skipping to completion")
            return "failed"
        
        logger.info("Story generation successful, proceeding to evaluation")
        return "success"
    
    def _should_regenerate(self, state: StorytellerState) -> str:
        """
        Determine if story should be regenerated based on evaluation.
        
        Args:
            state: Current workflow state
            
        Returns:
            "regenerate" or "proceed"
        """
        story_passed = state.get("story_passed", False)
        current_attempt = state.get("generation_attempts", 1)
        max_attempts = state.get("max_attempts", self.max_generation_attempts)
        
        # If story passed evaluation, proceed to completion
        if story_passed:
            logger.info("Story passed evaluation, proceeding to completion")
            return "proceed"
        
        # If we've reached max attempts, proceed anyway
        if current_attempt >= max_attempts:
            logger.info(f"Reached max attempts ({max_attempts}), proceeding with current story")
            return "proceed"
        
        # Otherwise, regenerate
        logger.info(f"Story failed evaluation, regenerating (attempt {current_attempt + 1})")
        return "regenerate"
    
    def _complete_workflow_node(self, state: StorytellerState) -> StorytellerState:
        """Node for completing the workflow and final cleanup."""
        logger.info("Completing workflow")
        
        # Mark workflow as complete
        state["workflow_complete"] = True
        
        # Log final results
        if state.get("story_passed", False):
            logger.info("Workflow completed successfully with approved story")
        else:
            logger.info("Workflow completed with story that may need improvement")
        
        logger.info("Workflow completed successfully")
        return state
    
    def run(self, user_prompt: str) -> Dict[str, Any]:
        """
        Run the complete storytelling workflow.
        
        Args:
            user_prompt: User's story idea
            
        Returns:
            Final state dictionary with story and metadata
        """
        logger.info(f"Starting storytelling workflow for: {user_prompt[:50]}...")
        
        # Initialize state
        initial_state = StorytellerState(
            user_prompt=user_prompt,
            category="",
            category_confidence=0.0,
            story=None,
            story_text="",
            generation_attempts=0,
            previous_story="",
            previous_story_object=None,
            evaluation_result=None,
            story_passed=False,
            failed_criteria=[],
            evaluation_feedback="",
            max_attempts=self.max_generation_attempts,
            current_attempt=0,
            workflow_complete=False,
            error_message=""
        )
        
        try:
            # Run workflow
            final_state = self.workflow.invoke(initial_state)
            
            logger.info("Storytelling workflow completed successfully")
            return dict(final_state)
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {str(e)}")
            # Return state with error information
            initial_state["error_message"] = f"Workflow failed: {str(e)}"
            initial_state["workflow_complete"] = True
            return dict(initial_state)
    
    def cleanup(self):
        """Clean up resources used by the workflow."""
        try:
            logger.info("Workflow resources cleaned up")
        except Exception as e:
            logger.warning(f"Error during workflow cleanup: {str(e)}")


# Factory function for creating workflow
def create_storyteller_workflow(
    classifier_model: str = "gpt-3.5-turbo",
    generator_model: str = "gpt-3.5-turbo", 
    judge_model: str = "gpt-3.5-turbo",
    max_attempts: int = 3
) -> StorytellerWorkflow:
    """
    Factory function to create a StorytellerWorkflow.
    
    Args:
        classifier_model: Model for category classification
        generator_model: Model for story generation
        judge_model: Model for story evaluation
        max_attempts: Maximum generation attempts
        
    Returns:
        Configured StorytellerWorkflow instance
    """
    return StorytellerWorkflow(
        classifier_model=classifier_model,
        generator_model=generator_model,
        judge_model=judge_model,
        max_generation_attempts=max_attempts
    )
