import nltk
import numpy as np
from collections import Counter
from typing import Dict, List
import re
import string

class StylometricAnalyzer:
    """Perform stylometric analysis for authorship attribution"""
    
    def __init__(self):
        nltk.download('averaged_perceptron_tagger', quiet=True)
        nltk.download('punkt', quiet=True)
        
    def analyze_style(self, text: str) -> Dict:
        """Comprehensive stylometric analysis"""
        
        # Clean text
        clean_text = self._clean_text(text)
        words = nltk.word_tokenize(clean_text)
        sentences = nltk.sent_tokenize(text)
        
        # Calculate various stylometric features
        features = {
            # Lexical features
            'avg_word_length': np.mean([len(word) for word in words]),
            'vocabulary_richness': len(set(words)) / max(len(words), 1),
            'sentence_length_variation': np.std([len(s.split()) for s in sentences]),
            
            # Syntactic features
            'pos_distribution': self._get_pos_distribution(text),
            'punctuation_frequency': self._get_punctuation_frequency(text),
            
            # Character-level features
            'character_frequency': self._get_character_frequency(text),
            
            # Semantic features
            'complexity_score': self._calculate_complexity(text),
            'formality_score': self._calculate_formality(words),
        }
        
        return features
    
    def _clean_text(self, text: str) -> str:
        """Clean text for analysis"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:\'"()-]', '', text)
        return text.strip()
    
    def _get_pos_distribution(self, text: str) -> Dict:
        """Get part-of-speech distribution"""
        words = nltk.word_tokenize(text)
        pos_tags = nltk.pos_tag(words)
        pos_counts = Counter([tag for _, tag in pos_tags])
        total_words = len(words)
        
        # Convert to percentages
        pos_distribution = {tag: count/total_words for tag, count in pos_counts.items()}
        return dict(pos_distribution)
    
    def _get_punctuation_frequency(self, text: str) -> Dict:
        """Get punctuation frequency"""
        punct_counts = Counter([char for char in text if char in string.punctuation])
        total_chars = len(text)
        
        return {punct: count/total_chars for punct, count in punct_counts.items()}
    
    def _get_character_frequency(self, text: str) -> Dict:
        """Get character frequency distribution"""
        char_counts = Counter(text.lower())
        total_chars = len(text)
        
        # Return only top 10 most frequent characters
        top_chars = dict(char_counts.most_common(10))
        return {char: count/total_chars for char, count in top_chars.items()}
    
    def _calculate_complexity(self, text: str) -> float:
        """Calculate text complexity score"""
        sentences = nltk.sent_tokenize(text)
        words = nltk.word_tokenize(text)
        
        # Simple complexity metric based on sentence length and word length
        avg_sentence_length = len(words) / max(len(sentences), 1)
        avg_word_length = np.mean([len(word) for word in words])
        
        complexity = (avg_sentence_length * 0.6) + (avg_word_length * 0.4)
        return complexity
    
    def _calculate_formality(self, words: List[str]) -> float:
        """Calculate formality score"""
        # Simple formality metric
        formal_words = set(['therefore', 'however', 'moreover', 'furthermore', 'consequently'])
        informal_words = set(['gonna', 'wanna', 'yeah', 'ok', 'cool'])
        
        formal_count = sum(1 for word in words if word.lower() in formal_words)
        informal_count = sum(1 for word in words if word.lower() in informal_words)
        
        if formal_count + informal_count == 0:
            return 0.5  # Neutral
        
        return formal_count / (formal_count + informal_count)
    
    def compare_styles(self, text1: str, text2: str) -> Dict:
        """Compare stylometric features between two texts"""
        style1 = self.analyze_style(text1)
        style2 = self.analyze_style(text2)
        
        # Calculate similarity score
        similarity_scores = {}
        
        # Compare numerical features
        numerical_features = ['avg_word_length', 'vocabulary_richness', 'sentence_length_variation', 
                            'complexity_score', 'formality_score']
        
        for feature in numerical_features:
            if feature in style1 and feature in style2:
                diff = abs(style1[feature] - style2[feature])
                similarity_scores[feature] = 1 - min(diff, 1)  # Normalize to 0-1
        
        overall_similarity = np.mean(list(similarity_scores.values()))
        
        return {
            'similarity_score': overall_similarity,
            'feature_similarities': similarity_scores,
            'style1_features': style1,
            'style2_features': style2
        }
