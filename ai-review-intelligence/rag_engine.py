"""
RAG (Retrieval Augmented Generation) Engine for generating insights and recommendations.

This module:
1. Takes user queries and retrieved reviews
2. Uses LLM (OpenAI GPT) to generate insights
3. Provides structured output including:
   - Key complaints
   - Positive aspects
   - Summary
   - Buy/Avoid recommendation
   - Seller improvement suggestions
   - Alternative product recommendations
"""

import os
from typing import List, Dict, Any, Optional
from openai import OpenAI


class RAGEngine:
    """RAG Engine for generating insights from retrieved reviews."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize the RAG engine.
        
        Args:
            api_key: OpenAI API key (if None, reads from OPENAI_API_KEY env var)
            model: OpenAI model to use
        """
        self.model = model
        
        # Initialize OpenAI client
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Warning: OPENAI_API_KEY not found. Using placeholder mode.")
            self.client = None
            self.use_placeholder = True
        else:
            self.client = OpenAI(api_key=api_key)
            self.use_placeholder = False
    
    
    def _format_reviews_for_prompt(self, reviews: List[Dict[str, Any]]) -> str:
        """
        Format retrieved reviews for the LLM prompt.
        
        Args:
            reviews: List of review dictionaries
            
        Returns:
            Formatted string of reviews
        """
        formatted = []
        for i, review in enumerate(reviews, 1):
            formatted.append(
                f"Review {i} (Rating: {review['rating']}/5):\n"
                f"{review['review_text']}\n"
            )
        return "\n".join(formatted)
    
    
    def _create_rag_prompt(self, query: str, reviews: str) -> str:
        """
        Create the RAG prompt for the LLM.
        
        Args:
            query: User's query
            reviews: Formatted reviews text
            
        Returns:
            Complete prompt string
        """
        prompt = f"""You are an AI product review analyst. Analyze the following product reviews and answer the user's question.

User Query: {query}

Product Reviews:
{reviews}

Please provide a comprehensive analysis in the following structured format:

## Key Complaints
[List the main issues, problems, or negative feedback mentioned in the reviews]

## Positive Aspects
[List the main positive points, strengths, or things users liked about the product]

## Summary
[Provide a concise summary of the overall sentiment and key points from the reviews]

## Buy/Avoid Recommendation
[Provide a clear recommendation: Should a customer buy or avoid this product? Explain your reasoning based on the reviews]

## Seller Improvement Suggestions
[Based on the complaints and feedback, suggest specific improvements the seller should make to the product]

## Alternative Product Recommendations
[If there are significant issues, suggest what features or characteristics customers should look for in alternative products based on what users liked in positive reviews]

Be specific, data-driven, and reference the actual reviews in your analysis."""
        
        return prompt
    
    
    def _generate_with_openai(self, prompt: str) -> str:
        """
        Generate response using OpenAI API.
        
        Args:
            prompt: Complete prompt string
            
        Returns:
            Generated response text
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant that analyzes product reviews and provides insights."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    
    def _generate_placeholder_response(self, query: str, reviews: List[Dict[str, Any]]) -> str:
        """
        Generate a placeholder response when OpenAI API is not available.
        
        Args:
            query: User's query
            reviews: List of review dictionaries
            
        Returns:
            Placeholder response text
        """
        # Analyze reviews locally
        ratings = [r['rating'] for r in reviews]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        
        positive_reviews = [r for r in reviews if r['rating'] >= 4]
        negative_reviews = [r for r in reviews if r['rating'] <= 2]
        
        # Extract common themes (simplified)
        complaints = []
        positives = []
        
        for review in negative_reviews:
            text_lower = review['review_text'].lower()
            if 'broken' in text_lower or 'stopped working' in text_lower:
                complaints.append("Product durability/reliability issues")
            if 'poor' in text_lower or 'bad' in text_lower:
                complaints.append("Quality concerns")
            if 'disconnect' in text_lower or 'connection' in text_lower:
                complaints.append("Connectivity problems")
        
        for review in positive_reviews:
            text_lower = review['review_text'].lower()
            if 'excellent' in text_lower or 'great' in text_lower:
                positives.append("High quality and performance")
            if 'comfortable' in text_lower or 'ergonomic' in text_lower:
                positives.append("Good design and comfort")
            if 'battery' in text_lower and 'good' in text_lower:
                positives.append("Good battery life")
        
        response = f"""## Key Complaints
{chr(10).join(set(complaints)) if complaints else "No major complaints found in the retrieved reviews."}

## Positive Aspects
{chr(10).join(set(positives)) if positives else "Limited positive feedback in retrieved reviews."}

## Summary
Based on {len(reviews)} reviews analyzed, the average rating is {avg_rating:.1f}/5. 
{len(positive_reviews)} reviews are positive (4+ stars) and {len(negative_reviews)} are negative (2 or fewer stars).

## Buy/Avoid Recommendation
{'Recommend BUYING' if avg_rating >= 3.5 else 'Recommend AVOIDING'} this product. 
Average rating of {avg_rating:.1f}/5 suggests {'positive' if avg_rating >= 3.5 else 'mixed to negative'} user experience.

## Seller Improvement Suggestions
1. Address durability issues mentioned in reviews
2. Improve quality control processes
3. Enhance customer support responsiveness
4. Consider design improvements based on user feedback

## Alternative Product Recommendations
Based on positive reviews, customers should look for products with:
- Strong build quality and durability
- Reliable connectivity/functionality
- Good customer support
- Features that users specifically praised in positive reviews

Note: This is a placeholder response. For full analysis, please configure OpenAI API key."""
        
        return response
    
    
    def generate_insights(
        self,
        query: str,
        retrieved_reviews: List[Dict[str, Any]]
    ) -> str:
        """
        Generate insights and recommendations from retrieved reviews using RAG.
        
        Args:
            query: User's query
            retrieved_reviews: List of review dictionaries from semantic search
            
        Returns:
            Formatted insights and recommendations
        """
        if not retrieved_reviews:
            return "No reviews found to analyze. Please try a different query or product."
        
        # Format reviews for prompt
        reviews_text = self._format_reviews_for_prompt(retrieved_reviews)
        
        # Generate response
        if self.use_placeholder:
            response = self._generate_placeholder_response(query, retrieved_reviews)
        else:
            prompt = self._create_rag_prompt(query, reviews_text)
            response = self._generate_with_openai(prompt)
        
        return response


def generate_insights(
    query: str,
    retrieved_reviews: List[Dict[str, Any]],
    api_key: Optional[str] = None
) -> str:
    """
    Convenience function to generate insights.
    
    Args:
        query: User's query
        retrieved_reviews: List of review dictionaries
        api_key: Optional OpenAI API key
        
    Returns:
        Formatted insights and recommendations
    """
    rag_engine = RAGEngine(api_key=api_key)
    return rag_engine.generate_insights(query, retrieved_reviews)


if __name__ == "__main__":
    # Example usage
    print("Testing RAG Engine...")
    
    # Sample retrieved reviews
    sample_reviews = [
        {
            'review_text': 'Great product! Works perfectly and battery lasts long.',
            'rating': 5,
            'product_id': 'PROD001'
        },
        {
            'review_text': 'Stopped working after 2 months. Very disappointed.',
            'rating': 2,
            'product_id': 'PROD001'
        },
        {
            'review_text': 'Good value for money. Some minor issues but overall satisfied.',
            'rating': 4,
            'product_id': 'PROD001'
        }
    ]
    
    rag_engine = RAGEngine()
    query = "Is this product worth buying?"
    
    insights = rag_engine.generate_insights(query, sample_reviews)
    print("\n" + "="*50)
    print("Generated Insights:")
    print("="*50)
    print(insights)
