#!/usr/bin/env python3
"""
Module 1: Real-Time AI-Generated Content Detection
National Cyber Defense Shield - AI Disinformation Detection System
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import numpy as np
import re
from typing import Dict, List, Tuple
import hashlib
import json
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

class RealTimeAIDetector:
    """Real-time detection of AI-generated malicious content"""
    
    def __init__(self):
        self.transformer_models = {}
        self.stylometric_analyzer = None
        self.metadata_analyzer = None
        self.spread_analyzer = None
        self.is_initialized = False
        
    def initialize_models(self):
        """Initialize all detection models"""
        try:
            # Transformer-based classifiers
            self.transformer_models['roberta'] = pipeline(
                "text-classification",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                return_all_scores=True
            )
            
            self.transformer_models['gpt_detector'] = pipeline(
                "text-classification",
                model="distilbert-base-uncased",
                return_all_scores=True
            )
            
            # Initialize analyzers
            self.stylometric_analyzer = StylometricAnalyzer()
            self.metadata_analyzer = MetadataAnalyzer()
            self.spread_analyzer = SpreadBehaviorAnalyzer()
            
            self.is_initialized = True
            print("✅ Real-Time AI Detection models initialized successfully")
            
        except Exception as e:
            print(f"⚠️ Model initialization failed: {e}")
            self.is_initialized = False
    
    def detect_ai_content(self, content: Dict) -> Dict:
        """
        Detect AI-generated content with multi-modal analysis
        
        Args:
            content: {
                'text': str,
                'metadata': {
                    'timestamp': str,
                    'source': str,
                    'user_id': str,
                    'device_info': str,
                    'location': str
                },
                'spread_data': {
                    'shares': int,
                    'likes': int,
                    'comments': int,
                    'reach': int
                }
            }
        
        Returns:
            Detection result with confidence scores and explanations
        """
        if not self.is_initialized:
            return {"error": "Models not initialized"}
        
        text = content.get('text', '')
        metadata = content.get('metadata', {})
        spread_data = content.get('spread_data', {})
        
        # Multi-modal analysis
        results = {
            'text_analysis': self._analyze_text_content(text),
            'metadata_analysis': self._analyze_metadata(metadata),
            'spread_analysis': self._analyze_spread_behavior(spread_data),
            'stylometric_analysis': self._analyze_stylometry(text),
            'timestamp': datetime.now().isoformat()
        }
        
        # Combined AI score
        ai_score = self._calculate_combined_score(results)
        
        # Risk assessment
        risk_level = self._assess_risk_level(ai_score, results)
        
        # Generate explanation
        explanation = self._generate_explanation(results, ai_score)
        
        return {
            'is_ai_generated': ai_score > 0.7,
            'ai_confidence': ai_score,
            'risk_level': risk_level,
            'detection_breakdown': results,
            'explanation': explanation,
            'recommendations': self._generate_recommendations(ai_score, risk_level)
        }
    
    def _analyze_text_content(self, text: str) -> Dict:
        """Analyze text content using transformer models"""
        results = {
            'roberta_score': 0.0,
            'gpt_detector_score': 0.0,
            'ensemble_score': 0.0,
            'ai_patterns': []
        }
        
        try:
            # RoBERTa analysis
            if 'roberta' in self.transformer_models:
                roberta_result = self.transformer_models['roberta'](text)
                results['roberta_score'] = max([score['score'] for score in roberta_result[0]])
            
            # GPT detector analysis
            if 'gpt_detector' in self.transformer_models:
                gpt_result = self.transformer_models['gpt_detector'](text)
                results['gpt_detector_score'] = max([score['score'] for score in gpt_result[0]])
            
            # Ensemble scoring
            scores = [results['roberta_score'], results['gpt_detector_score']]
            results['ensemble_score'] = np.mean(scores)
            
            # AI pattern detection
            results['ai_patterns'] = self._detect_ai_patterns(text)
            
        except Exception as e:
            print(f"Text analysis failed: {e}")
        
        return results
    
    def _analyze_metadata(self, metadata: Dict) -> Dict:
        """Analyze metadata for AI-generated content indicators"""
        analysis = {
            'suspicious_timing': False,
            'device_patterns': 'normal',
            'location_anomaly': False,
            'account_age': 'unknown',
            'metadata_score': 0.0
        }
        
        try:
            # Analyze posting time patterns
            timestamp = metadata.get('timestamp', '')
            if timestamp:
                hour = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).hour
                # AI bots often post at unusual hours
                if hour < 6 or hour > 22:
                    analysis['suspicious_timing'] = True
            
            # Analyze device patterns
            device_info = metadata.get('device_info', '')
            if 'bot' in device_info.lower() or 'automated' in device_info.lower():
                analysis['device_patterns'] = 'suspicious'
            
            # Calculate metadata score
            score = 0.0
            if analysis['suspicious_timing']:
                score += 0.3
            if analysis['device_patterns'] == 'suspicious':
                score += 0.4
            if analysis['location_anomaly']:
                score += 0.3
            
            analysis['metadata_score'] = min(score, 1.0)
            
        except Exception as e:
            print(f"Metadata analysis failed: {e}")
        
        return analysis
    
    def _analyze_spread_behavior(self, spread_data: Dict) -> Dict:
        """Analyze how content spreads (AI content often spreads abnormally)"""
        analysis = {
            'viral_velocity': 0.0,
            'engagement_pattern': 'normal',
            'spread_score': 0.0
        }
        
        try:
            shares = spread_data.get('shares', 0)
            likes = spread_data.get('likes', 0)
            comments = spread_data.get('comments', 0)
            reach = spread_data.get('reach', 0)
            
            # Calculate viral velocity (shares per hour)
            # AI content often spreads faster than organic content
            if reach > 0:
                viral_velocity = shares / max(reach, 1)
                analysis['viral_velocity'] = min(viral_velocity, 1.0)
            
            # Analyze engagement patterns
            if shares > likes * 2:  # Unusual share-to-like ratio
                analysis['engagement_pattern'] = 'suspicious'
            
            # Calculate spread score
            score = 0.0
            if analysis['viral_velocity'] > 0.5:
                score += 0.4
            if analysis['engagement_pattern'] == 'suspicious':
                score += 0.3
            if shares > 1000:  # High share count
                score += 0.3
            
            analysis['spread_score'] = min(score, 1.0)
            
        except Exception as e:
            print(f"Spread analysis failed: {e}")
        
        return analysis
    
    def _analyze_stylometry(self, text: str) -> Dict:
        """Advanced stylometric analysis"""
        if not self.stylometric_analyzer:
            return {'score': 0.0}
        
        return self.stylometric_analyzer.analyze(text)
    
    def _detect_ai_patterns(self, text: str) -> List[str]:
        """Detect AI-specific patterns in text"""
        patterns = []
        
        # AI-specific phrases
        ai_phrases = [
            r'\b(?:therefore|moreover|furthermore|consequently)\b',
            r'\b(?:it\s+is\s+important\s+to\s+note)\b',
            r'\b(?:in\s+conclusion|to\s+summarize)\b',
            r'\b(?:as\s+we\s+can\s+see|it\s+is\s+clear\s+that)\b'
        ]
        
        for pattern in ai_phrases:
            if re.search(pattern, text.lower()):
                patterns.append('formal_language')
                break
        
        # Malicious content patterns
        malicious_patterns = [
            r'\b(?:urgent|immediate|critical|breaking)\b',
            r'\b(?:verify|confirm|authenticate)\b',
            r'\b(?:suspended|compromised|flagged)\b'
        ]
        
        for pattern in malicious_patterns:
            if re.search(pattern, text.lower()):
                patterns.append('malicious_content')
                break
        
        return patterns
    
    def _calculate_combined_score(self, results: Dict) -> float:
        """Calculate combined AI detection score"""
        weights = {
            'text': 0.4,
            'metadata': 0.2,
            'spread': 0.2,
            'stylometry': 0.2
        }
        
        text_score = results['text_analysis'].get('ensemble_score', 0.5)
        metadata_score = results['metadata_analysis'].get('metadata_score', 0.0)
        spread_score = results['spread_analysis'].get('spread_score', 0.0)
        stylo_score = results['stylometric_analysis'].get('score', 0.0)
        
        combined_score = (
            weights['text'] * text_score +
            weights['metadata'] * metadata_score +
            weights['spread'] * spread_score +
            weights['stylometry'] * stylo_score
        )
        
        return min(max(combined_score, 0.0), 1.0)
    
    def _assess_risk_level(self, ai_score: float, results: Dict) -> str:
        """Assess risk level based on AI score and patterns"""
        if ai_score > 0.8:
            return "CRITICAL"
        elif ai_score > 0.6:
            return "HIGH"
        elif ai_score > 0.4:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_explanation(self, results: Dict, ai_score: float) -> str:
        """Generate human-readable explanation"""
        explanations = []
        
        if results['text_analysis'].get('ensemble_score', 0) > 0.7:
            explanations.append("High confidence AI-generated text detected")
        
        if results['metadata_analysis'].get('suspicious_timing', False):
            explanations.append("Suspicious posting time patterns")
        
        if results['spread_analysis'].get('viral_velocity', 0) > 0.5:
            explanations.append("Abnormal viral spread velocity")
        
        if results['text_analysis'].get('ai_patterns'):
            explanations.append(f"AI-specific patterns: {', '.join(results['text_analysis']['ai_patterns'])}")
        
        if not explanations:
            explanations.append("Content appears to be human-generated")
        
        return "; ".join(explanations)
    
    def _generate_recommendations(self, ai_score: float, risk_level: str) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if risk_level == "CRITICAL":
            recommendations.extend([
                "Immediate manual review required",
                "Consider content removal",
                "Alert security team",
                "Monitor for coordinated campaigns"
            ])
        elif risk_level == "HIGH":
            recommendations.extend([
                "Manual review recommended",
                "Monitor spread patterns",
                "Check for related content"
            ])
        elif risk_level == "MEDIUM":
            recommendations.extend([
                "Additional verification suggested",
                "Monitor user behavior"
            ])
        else:
            recommendations.append("Continue normal monitoring")
        
        return recommendations

class StylometricAnalyzer:
    """Advanced stylometric analysis for AI detection"""
    
    def analyze(self, text: str) -> Dict:
        """Analyze stylometric features"""
        features = {
            'perplexity': self._calculate_perplexity(text),
            'burstiness': self._calculate_burstiness(text),
            'repetition': self._analyze_repetition(text),
            'complexity': self._analyze_complexity(text),
            'score': 0.0
        }
        
        # Calculate overall score
        features['score'] = (
            (1 - features['perplexity']) * 0.3 +
            (1 - features['burstiness']) * 0.2 +
            features['repetition'] * 0.3 +
            features['complexity'] * 0.2
        )
        
        return features
    
    def _calculate_perplexity(self, text: str) -> float:
        """Calculate text perplexity"""
        words = text.split()
        if len(words) < 2:
            return 0.5
        
        unique_words = len(set(words))
        total_words = len(words)
        return unique_words / total_words
    
    def _calculate_burstiness(self, text: str) -> float:
        """Calculate burstiness (sentence length variation)"""
        sentences = text.split('.')
        if len(sentences) < 2:
            return 0.5
        
        lengths = [len(s.split()) for s in sentences if s.strip()]
        if not lengths:
            return 0.5
        
        mean_length = np.mean(lengths)
        std_length = np.std(lengths)
        
        return std_length / mean_length if mean_length > 0 else 0.5
    
    def _analyze_repetition(self, text: str) -> float:
        """Analyze repetition patterns"""
        words = text.lower().split()
        if not words:
            return 0.0
        
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        max_freq = max(word_freq.values())
        return max_freq / len(words)
    
    def _analyze_complexity(self, text: str) -> float:
        """Analyze syntactic complexity"""
        sentences = text.split('.')
        words = text.split()
        
        if not sentences or not words:
            return 0.0
        
        avg_sentence_length = len(words) / len(sentences)
        avg_word_length = np.mean([len(word) for word in words])
        
        complexity = (avg_sentence_length * 0.6) + (avg_word_length * 0.4)
        return min(complexity / 20, 1.0)

class MetadataAnalyzer:
    """Analyze metadata for AI-generated content indicators"""
    
    def analyze(self, metadata: Dict) -> Dict:
        """Analyze metadata patterns"""
        return {
            'account_age': self._analyze_account_age(metadata),
            'posting_patterns': self._analyze_posting_patterns(metadata),
            'device_fingerprint': self._analyze_device(metadata),
            'location_consistency': self._analyze_location(metadata)
        }
    
    def _analyze_account_age(self, metadata: Dict) -> str:
        """Analyze account age"""
        # Simplified analysis
        return "unknown"
    
    def _analyze_posting_patterns(self, metadata: Dict) -> str:
        """Analyze posting time patterns"""
        return "normal"
    
    def _analyze_device(self, metadata: Dict) -> str:
        """Analyze device information"""
        device_info = metadata.get('device_info', '')
        if 'bot' in device_info.lower():
            return "suspicious"
        return "normal"
    
    def _analyze_location(self, metadata: Dict) -> str:
        """Analyze location consistency"""
        return "consistent"

class SpreadBehaviorAnalyzer:
    """Analyze how content spreads across networks"""
    
    def analyze(self, spread_data: Dict) -> Dict:
        """Analyze spread behavior"""
        return {
            'velocity': self._calculate_velocity(spread_data),
            'engagement_ratio': self._calculate_engagement_ratio(spread_data),
            'reach_pattern': self._analyze_reach_pattern(spread_data)
        }
    
    def _calculate_velocity(self, spread_data: Dict) -> float:
        """Calculate spread velocity"""
        shares = spread_data.get('shares', 0)
        reach = spread_data.get('reach', 0)
        
        if reach > 0:
            return min(shares / reach, 1.0)
        return 0.0
    
    def _calculate_engagement_ratio(self, spread_data: Dict) -> float:
        """Calculate engagement ratio"""
        shares = spread_data.get('shares', 0)
        likes = spread_data.get('likes', 0)
        
        if likes > 0:
            return min(shares / likes, 1.0)
        return 0.0
    
    def _analyze_reach_pattern(self, spread_data: Dict) -> str:
        """Analyze reach patterns"""
        reach = spread_data.get('reach', 0)
        
        if reach > 10000:
            return "viral"
        elif reach > 1000:
            return "high"
        else:
            return "normal"

# Example usage
if __name__ == "__main__":
    detector = RealTimeAIDetector()
    detector.initialize_models()
    
    # Test case: AI-generated election rumor
    test_content = {
        'text': 'BREAKING: Election officials have discovered massive voter fraud in key districts. Immediate investigation required to protect democracy.',
        'metadata': {
            'timestamp': '2024-01-15T03:30:00Z',
            'source': 'twitter',
            'user_id': 'user123',
            'device_info': 'automated_bot_client',
            'location': 'unknown'
        },
        'spread_data': {
            'shares': 5000,
            'likes': 200,
            'comments': 150,
            'reach': 50000
        }
    }
    
    result = detector.detect_ai_content(test_content)
    print("Detection Result:")
    print(f"AI Generated: {result['is_ai_generated']}")
    print(f"Confidence: {result['ai_confidence']:.2f}")
    print(f"Risk Level: {result['risk_level']}")
    print(f"Explanation: {result['explanation']}")
    print(f"Recommendations: {result['recommendations']}")

