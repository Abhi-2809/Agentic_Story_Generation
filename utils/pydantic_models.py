"""
Pydantic models for LLMStoryTeller application.
Defines data structures for story evaluation, generation, and validation.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum
from PIL import Image


class StoryCategory(str, Enum):
    """Story categories for classification."""
    ADVENTURE = "Adventure"
    FUNNY = "Funny"
    FANTASY = "Fantasy"
    MORAL = "Moral"


class MetricResult(BaseModel):
    """Individual metric evaluation result."""
    status: str = Field(description="Status: pass or fail")
    feedback: str = Field(description="Feedback for this metric")


class StoryEvaluation(BaseModel):
    """
    Pydantic model for story evaluation by LLM Judge.
    Matches the new prompt structure with metrics and overall decision.
    """
    metrics: Dict[str, MetricResult] = Field(
        description="Dictionary of metric results (safety_appropriateness, language_readability, engagement_flow, category_alignment)"
    )
    overall_decision: str = Field(
        description="Overall decision: APPROVE or REJECT",
        pattern="^(APPROVE|REJECT)$"
    )
    consolidated_feedback: str = Field(
        description="Consolidated feedback paragraph"
    )


class StorySection(BaseModel):
    """Individual section of a story."""
    title: str = Field(description="Title of the story section")
    content: str = Field(description="Content of the story section")
    image_prompt: Optional[str] = Field(default=None, description="Prompt for generating corresponding image (optional)")
    image: Optional[Any] = Field(default=None, description="Generated PIL Image object for this section")
    
    class Config:
        arbitrary_types_allowed = True  # Allow PIL Image objects


class Story(BaseModel):
    """Complete story structure with sections."""
    title: str = Field(description="Overall story title")
    category: StoryCategory = Field(description="Story category")
    sections: List[StorySection] = Field(description="List of story sections")
    target_age: str = Field(default="5-10", description="Target age group")
    cover_image: Optional[Any] = Field(default=None, description="Generated PIL Image object for the story cover")
    
    class Config:
        arbitrary_types_allowed = True  # Allow PIL Image objects


class CategoryClassification(BaseModel):
    """Result of story category classification."""
    category: StoryCategory = Field(description="Classified story category")
    confidence: float = Field(
        description="Confidence score between 0 and 1",
        ge=0.0,
        le=1.0
    )


class EvaluationResult(BaseModel):
    """Result of story evaluation including pass/fail status."""
    evaluation: StoryEvaluation
    passed: bool = Field(description="Whether the story passed all criteria")
    failed_criteria: List[str] = Field(
        default_factory=list,
        description="List of criteria that failed"
    )
    feedback: str = Field(
        default="",
        description="Feedback for improvement if story failed"
    )


class GenerationRequest(BaseModel):
    """Request for story generation."""
    user_prompt: str = Field(description="User's story idea")
    category: StoryCategory = Field(description="Story category")
    previous_attempt: Optional[str] = Field(
        default=None,
        description="Previous story attempt if regenerating"
    )
    improvement_areas: List[str] = Field(
        default_factory=list,
        description="Areas to improve from previous evaluation"
    )


class ImageGenerationRequest(BaseModel):
    """Request for image generation."""
    prompt: str = Field(description="Image generation prompt")
    section_title: str = Field(description="Title of the story section")
    style: str = Field(
        default="colorful, friendly, children's book illustration",
        description="Art style for the image"
    )


class UserInteraction(BaseModel):
    """User interaction options after story completion."""
    action: str = Field(description="User's chosen action")
    modification_request: Optional[str] = Field(
        default=None,
        description="Specific modification request if applicable"
    )


class RandomStoryIdea(BaseModel):
    """Random story idea for user inspiration."""
    prompt: str = Field(description="Random story prompt for inspiration")
    category: StoryCategory = Field(description="Suggested category for the story")
    description: str = Field(description="Brief description of the story concept")


# Validation functions
def validate_story_evaluation(evaluation: StoryEvaluation) -> EvaluationResult:
    """
    Validate story evaluation against criteria and return result.
    
    Args:
        evaluation: StoryEvaluation object to validate
        
    Returns:
        EvaluationResult with pass/fail status and feedback
    """
    # Check overall decision
    passed = evaluation.overall_decision == "APPROVE"
    
    # Collect failed criteria
    failed_criteria = []
    for metric_name, metric_result in evaluation.metrics.items():
        if metric_result.status == "fail":
            failed_criteria.append(metric_name)
    
    # Use consolidated feedback from evaluation
    feedback = evaluation.consolidated_feedback if not passed else ""
    
    return EvaluationResult(
        evaluation=evaluation,
        passed=passed,
        failed_criteria=failed_criteria,
        feedback=feedback
    )
