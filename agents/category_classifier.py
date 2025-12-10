"""
Category Classifier Agent for LLMStoryTeller.
Classifies user story ideas into one of four categories: Adventure, Funny, Fantasy, Moral.
"""

import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from utils.pydantic_models import CategoryClassification, StoryCategory
from utils.prompts import PromptTemplates

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CategoryClassifierAgent:
    """
    Agent responsible for classifying story ideas into categories.
    Uses OpenAI LLM via LangChain to determine the most appropriate category.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0.1):
        """
        Initialize the category classifier agent.
        
        Args:
            model_name: OpenAI model to use for classification
            temperature: Temperature for LLM generation (low for consistent classification)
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
            max_tokens=50,  # Short response expected
            api_key=api_key  # Explicitly pass the API key
        )
        self.prompt_templates = PromptTemplates()
        
    def classify_story_idea(self, user_prompt: str) -> CategoryClassification:
        """
        Classify a user's story idea into one of the four categories.
        
        Args:
            user_prompt: The user's story idea input
            
        Returns:
            CategoryClassification object with category and confidence
            
        Raises:
            ValueError: If classification fails or returns invalid category
        """
        logger.info(f"Classifying story idea: {user_prompt[:50]}...")
        
        try:
            # Get classification prompt
            classification_prompt = self.prompt_templates.get_category_classifier_prompt(user_prompt)
            
            # Call LLM for classification
            messages = [HumanMessage(content=classification_prompt)]
            response = self.llm.invoke(messages)
            
            # Extract category from response
            category_text = response.content.strip()
            logger.info(f"LLM classification response: {category_text}")
            
            # Validate and convert to StoryCategory enum
            try:
                category = StoryCategory(category_text)
            except ValueError:
                # Try to match partial or case-insensitive responses
                category_text_lower = category_text.lower()
                category_mapping = {
                    "adventure": StoryCategory.ADVENTURE,
                    "funny": StoryCategory.FUNNY,
                    "fantasy": StoryCategory.FANTASY,
                    "moral": StoryCategory.MORAL
                }
                
                if category_text_lower in category_mapping:
                    category = category_mapping[category_text_lower]
                else:
                    # Default to Adventure if classification is unclear
                    logger.warning(f"Could not parse category '{category_text}', defaulting to Adventure")
                    category = StoryCategory.ADVENTURE
            
            # Calculate confidence based on response clarity
            confidence = self._calculate_confidence(category_text, user_prompt)
            
            result = CategoryClassification(
                category=category,
                confidence=confidence
            )
            
            logger.info(f"Classification result: {category.value} (confidence: {confidence:.2f})")
            return result
            
        except Exception as e:
            logger.error(f"Error in story classification: {str(e)}")
            # Return default classification in case of error
            return CategoryClassification(
                category=StoryCategory.ADVENTURE,
                confidence=0.5
            )
    
    def _calculate_confidence(self, llm_response: str, user_prompt: str) -> float:
        """
        Calculate confidence score for the classification.
        
        Args:
            llm_response: The LLM's classification response
            user_prompt: Original user prompt
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        # Simple confidence calculation based on response clarity
        confidence = 0.8  # Base confidence
        
        # Check if response is exactly one of the expected categories
        valid_categories = [cat.value for cat in StoryCategory]
        if llm_response.strip() in valid_categories:
            confidence = 0.95
        
        # Check for keyword matches in user prompt to validate classification
        keyword_matches = self._check_keyword_matches(llm_response, user_prompt)
        if keyword_matches:
            confidence = min(confidence + 0.1, 1.0)
        
        return confidence
    
    def _check_keyword_matches(self, category: str, user_prompt: str) -> bool:
        """
        Check if user prompt contains keywords that match the classified category.
        
        Args:
            category: Classified category
            user_prompt: User's story prompt
            
        Returns:
            True if keywords match, False otherwise
        """
        user_prompt_lower = user_prompt.lower()
        
        category_keywords = {
            "Adventure": ["adventure", "journey", "quest", "explore", "travel", "discover"],
            "Funny": ["funny", "silly", "laugh", "joke", "humor", "comedy", "giggle"],
            "Fantasy": ["magic", "magical", "fairy", "dragon", "wizard", "enchant", "spell"],
            "Moral": ["learn", "lesson", "teach", "kind", "share", "honest", "friend"]
        }
        
        if category in category_keywords:
            keywords = category_keywords[category]
            return any(keyword in user_prompt_lower for keyword in keywords)
        
        return False
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        LangGraph node function for category classification.
        
        Args:
            state: Current state dictionary containing user_prompt
            
        Returns:
            Updated state with classification result
        """
        user_prompt = state.get("user_prompt", "")
        
        if not user_prompt:
            raise ValueError("No user_prompt found in state")
        
        # Perform classification
        classification = self.classify_story_idea(user_prompt)
        
        # Update state
        state["category"] = classification.category.value
        state["category_confidence"] = classification.confidence
        
        logger.info(f"Category classification completed: {classification.category.value}")
        
        return state


# Factory function for creating classifier agent
def create_category_classifier(model_name: str = "gpt-3.5-turbo") -> CategoryClassifierAgent:
    """
    Factory function to create a CategoryClassifierAgent.
    
    Args:
        model_name: OpenAI model name to use
        
    Returns:
        Configured CategoryClassifierAgent instance
    """
    return CategoryClassifierAgent(model_name=model_name)
