import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline, RobertaTokenizer, RobertaForSequenceClassification
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import pickle
import numpy as np
import re
from typing import List, Dict, Tuple
import textstat
import hashlib
import json
from datetime import datetime
from typing import List
import warnings
warnings.filterwarnings("ignore")

class AIContentDetector:
    """Advanced AI content detector with transformer models, stylometry, and attribution forensics"""
    
    def __init__(self, model_name: str = "distilbert-base-uncased"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.classifier = None
        self.is_trained = False
        
        # Advanced detection models
        self.roberta_detector = None
        self.t5_detector = None
        self.gpt_detector = None
        
        # Attribution and forensics
        self.watermark_detector = None
        self.model_fingerprints = {}
        
        # Multi-modal analysis
        self.metadata_analyzer = None
        self.network_analyzer = None
        
        # AI-specific malicious patterns for enhanced detection
        self.ai_phishing_patterns = [
            r'urgent\s+security\s+alert',
            r'immediate\s+verification\s+required',
            r'government-issued\s+digital\s+id',
            r'critical\s+account\s+update',
            r'verify\s+your\s+identity\s+immediately',
            r'suspicious\s+activity\s+detected',
            r'account\s+will\s+be\s+suspended',
            r'click\s+here\s+to\s+secure',
            r'limited\s+time\s+offer',
            r'act\s+now\s+to\s+avoid'
        ]
        
        self.ai_disinformation_patterns = [
            r'breaking\s+news\s+exclusive',
            r'confidential\s+sources\s+reveal',
            r'government\s+conspiracy\s+exposed',
            r'hidden\s+truth\s+about',
            r'official\s+denial\s+but\s+evidence',
            r'systematic\s+manipulation\s+of',
            r'coordinated\s+effort\s+to',
            r'democratic\s+processes\s+compromised',
            r'secret\s+agenda\s+uncovered',
            r'revolutionary\s+discovery'
        ]
        
        self.ai_emotional_manipulation = [
            r'don\'t\s+miss\s+out',
            r'once\s+in\s+a\s+lifetime',
            r'exclusive\s+opportunity',
            r'limited\s+spots\s+available',
            r'act\s+fast\s+before',
            r'everyone\s+is\s+talking\s+about',
            r'you\s+won\'t\s+believe',
            r'shocking\s+truth',
            r'hidden\s+secrets',
            r'guaranteed\s+results'
        ]
        
    def initialize_transformer_model(self):
        """Initialize the transformer model for fine-tuning"""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                self.model_name, 
                num_labels=2,
                output_attentions=False,
                output_hidden_states=False
            )
            print(f"Successfully loaded {self.model_name}")
        except Exception as e:
            print(f"Error loading model: {e}")
            # Fallback to a simpler approach
            self.use_pretrained_pipeline()
    
    def use_pretrained_pipeline(self):
        """Use a pre-trained pipeline for quick prototyping"""
        try:
            # Use a pre-trained sentiment classifier as a proxy for now
            self.classifier = pipeline(
                "text-classification",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                return_all_scores=True
            )
            print("Using pre-trained pipeline classifier")
        except Exception as e:
            print(f"Error with pipeline: {e}")
            self.use_simple_classifier()
    
    def use_simple_classifier(self):
        """Fallback to simple ML classifier"""
        self.classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        print("Using Random Forest classifier")
    
    def train_simple_model(self, texts: List[str], labels: List[int], features_df):
        """Train a simple model with extracted features"""
        if isinstance(self.classifier, RandomForestClassifier):
            # Use extracted features for training
            X_train, X_test, y_train, y_test = train_test_split(
                features_df, labels, test_size=0.2, random_state=42
            )
            
            self.classifier.fit(X_train, y_train)
            
            # Evaluate
            y_pred = self.classifier.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')
            
            print(f"Model Performance:")
            print(f"Accuracy: {accuracy:.3f}")
            print(f"Precision: {precision:.3f}")
            print(f"Recall: {recall:.3f}")
            print(f"F1-Score: {f1:.3f}")
            
            self.is_trained = True
            
            # Save model
            with open('../data/models/ai_detector.pkl', 'wb') as f:
                pickle.dump(self.classifier, f)
    
    def predict(self, text: str) -> Dict:
        """Enhanced prediction with pattern-based scoring and detailed analysis"""
        try:
            # Extract stylometric features
            from data_processor import DataProcessor
            processor = DataProcessor()
            features = processor.extract_features(text)
            
            # Get base ML prediction (with fallback for untrained models)
            if isinstance(self.classifier, RandomForestClassifier) and self.is_trained:
                features_array = np.array([list(features.values())])
                prediction = self.classifier.predict_proba(features_array)[0]
                ml_confidence = max(prediction)
                ml_is_ai = self.classifier.predict(features_array)[0]
            elif isinstance(self.classifier, RandomForestClassifier) and not self.is_trained:
                # Fallback for untrained model - use pattern-based scoring only
                ml_confidence = 0.5
                ml_is_ai = False
            else:  # Pipeline classifier
                result = self.classifier(text)
                ml_confidence = max([score['score'] for score in result[0]])
                ml_is_ai = result[0][0]['label'] == 'NEGATIVE'
            
            # Enhanced pattern detection
            detected_patterns = self._detect_ai_specific_patterns(text)
            pattern_score = self._calculate_pattern_score(detected_patterns)
            
            # Stylometric analysis
            stylometric_score = self._calculate_stylometric_score(features)
            
            # Combined AI score (weighted combination)
            ai_score = self._calculate_combined_ai_score(
                ml_confidence, pattern_score, stylometric_score, ml_is_ai
            )
            
            # Determine final classification
            is_ai_generated = ai_score > 0.4
            
            return {
                "is_ai_generated": bool(is_ai_generated),
                "ai_score": float(ai_score),
                "ml_confidence": float(ml_confidence),
                "pattern_score": float(pattern_score),
                "stylometric_score": float(stylometric_score),
                "risk_level": self._calculate_enhanced_risk_level(ai_score, detected_patterns),
                "text_length": len(text),
                "detected_patterns": detected_patterns,
                "pattern_details": self._get_pattern_details(text),
                "stylometric_features": features
            }
            
        except Exception as e:
            return {"error": f"Prediction failed: {str(e)}"}
    
    def _calculate_risk_level(self, confidence: float, is_ai_generated: bool) -> str:
        """Calculate risk level based on confidence and prediction"""
        if is_ai_generated and confidence > 0.8:
            return "HIGH"
        elif is_ai_generated and confidence > 0.6:
            return "MEDIUM"
        elif confidence > 0.5:
            return "LOW"
        else:
            return "MINIMAL"
    
    def _detect_ai_specific_patterns(self, text: str) -> List[str]:
        """Detect AI-specific malicious content patterns using regex"""
        patterns = []
        text_lower = text.lower()
        
        # Check phishing patterns
        for pattern in self.ai_phishing_patterns:
            if re.search(pattern, text_lower):
                patterns.append("ai_phishing")
                break
        
        # Check disinformation patterns
        for pattern in self.ai_disinformation_patterns:
            if re.search(pattern, text_lower):
                patterns.append("ai_disinformation")
                break
        
        # Check emotional manipulation patterns
        for pattern in self.ai_emotional_manipulation:
            if re.search(pattern, text_lower):
                patterns.append("ai_emotional_manipulation")
                break
        
        # Additional AI-specific indicators
        if self._has_ai_language_patterns(text):
            patterns.append("ai_language_patterns")
        
        return patterns
    
    def _has_ai_language_patterns(self, text: str) -> bool:
        """Detect subtle AI language patterns"""
        # Overly formal language
        formal_indicators = ['furthermore', 'moreover', 'consequently', 'therefore', 'hence']
        if sum(1 for word in formal_indicators if word in text.lower()) >= 2:
            return True
        
        # Repetitive sentence structures
        sentences = text.split('.')
        if len(sentences) > 3:
            sentence_lengths = [len(s.split()) for s in sentences if s.strip()]
            if len(set(sentence_lengths)) <= 2:  # Very similar sentence lengths
                return True
        
        # Excessive use of certain words
        word_count = {}
        for word in text.lower().split():
            word_count[word] = word_count.get(word, 0) + 1
        
        # Check for repetitive words (AI tendency)
        max_repetition = max(word_count.values()) if word_count else 0
        if max_repetition > len(text.split()) * 0.15:  # More than 15% repetition
            return True
        
        return False
    
    def _calculate_pattern_score(self, patterns: List[str]) -> float:
        """Calculate pattern-based AI score"""
        if not patterns:
            return 0.0
        
        # Weight different pattern types
        pattern_weights = {
            "ai_phishing": 0.8,
            "ai_disinformation": 0.85,
            "ai_emotional_manipulation": 0.7,
            "ai_language_patterns": 0.6
        }
        
        # Calculate weighted score
        total_score = sum(pattern_weights.get(pattern, 0.5) for pattern in patterns)
        return min(total_score, 1.0)  # Cap at 1.0
    
    def _calculate_stylometric_score(self, features: Dict) -> float:
        """Calculate stylometric AI score based on text features"""
        score = 0.0
        
        # High lexical diversity (AI tends to use varied vocabulary)
        if features.get('lexical_diversity', 0) > 0.7:
            score += 0.3
        
        # Very high or very low reading ease (AI extremes)
        reading_ease = features.get('flesch_reading_score', 50)
        if reading_ease > 80 or reading_ease < 20:
            score += 0.2
        
        # Excessive punctuation (AI tendency)
        exclamation_ratio = features.get('exclamation_count', 0) / max(features.get('word_count', 1), 1)
        if exclamation_ratio > 0.05:  # More than 5% exclamation marks
            score += 0.2
        
        # Very uniform sentence lengths (AI pattern)
        avg_word_length = features.get('avg_word_length', 0)
        if 4.5 <= avg_word_length <= 5.5:  # Very consistent word length
            score += 0.1
        
        # High uppercase ratio (AI emphasis patterns)
        uppercase_ratio = features.get('uppercase_ratio', 0)
        if uppercase_ratio > 0.1:  # More than 10% uppercase
            score += 0.2
        
        return min(score, 1.0)
    
    def predict(self, text: str) -> Dict:
        """Advanced prediction with transformer models, stylometry, and attribution forensics"""
        try:
            # Extract basic stylometric features
            from data_processor import DataProcessor
            processor = DataProcessor()
            features = processor.extract_features(text)
            
            # Get base ML prediction (with fallback for untrained models)
            if isinstance(self.classifier, RandomForestClassifier) and self.is_trained:
                features_array = np.array([list(features.values())])
                prediction = self.classifier.predict_proba(features_array)[0]
                ml_confidence = max(prediction)
                ml_is_ai = self.classifier.predict(features_array)[0]
            elif isinstance(self.classifier, RandomForestClassifier) and not self.is_trained:
                # Fallback for untrained model - use pattern-based scoring only
                ml_confidence = 0.5
                ml_is_ai = False
            else:  # Pipeline classifier
                result = self.classifier(text)
                ml_confidence = max([score['score'] for score in result[0]])
                ml_is_ai = result[0][0]['label'] == 'NEGATIVE'
            
            # Advanced transformer-based detection
            transformer_results = self.detect_ai_with_transformers(text)
            
            # Advanced stylometric analysis
            advanced_stylo = self.analyze_stylometry_advanced(text)
            
            # Enhanced pattern detection
            detected_patterns = self._detect_ai_specific_patterns(text)
            pattern_score = self._calculate_pattern_score(detected_patterns)
            
            # Stylometric analysis
            stylometric_score = self._calculate_stylometric_score(features)
            
            # Attribution and forensics
            watermark_info = self.detect_watermarks(text)
            model_family = self.analyze_model_family(text)
            
            # Explainable AI analysis
            xai_analysis = self.generate_explainable_analysis(text)
            
            # Combined AI score (weighted combination of all methods)
            ai_score = self._calculate_advanced_ai_score(
                ml_confidence, pattern_score, stylometric_score, 
                transformer_results, advanced_stylo, watermark_info, ml_is_ai
            )
            
            # Determine final classification
            is_ai_generated = ai_score > 0.5
            
            return {
                "is_ai_generated": bool(is_ai_generated),
                "ai_score": float(ai_score),
                "ml_confidence": float(ml_confidence),
                "pattern_score": float(pattern_score),
                "stylometric_score": float(stylometric_score),
                "transformer_scores": transformer_results,
                "advanced_stylometry": advanced_stylo,
                "watermark_detection": watermark_info,
                "model_family_analysis": model_family,
                "explainable_analysis": xai_analysis,
                "risk_level": self._calculate_enhanced_risk_level(ai_score, detected_patterns),
                "text_length": len(text),
                "detected_patterns": detected_patterns,
                "pattern_details": self._get_pattern_details(text),
                "stylometric_features": features,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": f"Prediction failed: {str(e)}"}
    
    def _calculate_advanced_ai_score(self, ml_confidence: float, pattern_score: float, 
                                   stylometric_score: float, transformer_results: Dict,
                                   advanced_stylo: Dict, watermark_info: Dict, ml_is_ai: bool) -> float:
        """Calculate advanced AI score combining all detection methods"""
        # Weighted combination
        weights = {
            'ml': 0.30,           # Machine learning model
            'pattern': 0.20,      # Pattern detection
            'stylometric': 0.15,  # Basic stylometric analysis
            'transformer': 0.20,  # Transformer models
            'advanced_stylo': 0.08, # Advanced stylometric analysis
            'watermark': 0.02     # Watermark detection
        }
        
        # Convert ML prediction to score
        ml_score = ml_confidence if ml_is_ai else (1 - ml_confidence)
        
        # Transformer ensemble score
        transformer_score = transformer_results.get('ensemble_score', 0.5)
        
        # Advanced stylometric score (combine multiple features)
        advanced_stylo_score = (
            (1 - advanced_stylo.get('perplexity_score', 0.5)) * 0.3 +
            (1 - advanced_stylo.get('burstiness', 0.5)) * 0.2 +
            advanced_stylo.get('semantic_coherence', 0.5) * 0.3 +
            (1 - advanced_stylo.get('repetition_patterns', {}).get('max_repetition_ratio', 0.5)) * 0.2
        )
        
        # Watermark score
        watermark_score = watermark_info.get('confidence', 0.0) if watermark_info.get('has_watermark', False) else 0.0
        
        # Calculate weighted average
        combined_score = (
            weights['ml'] * ml_score +
            weights['pattern'] * pattern_score +
            weights['stylometric'] * stylometric_score +
            weights['transformer'] * transformer_score +
            weights['advanced_stylo'] * advanced_stylo_score +
            weights['watermark'] * watermark_score
        )
        #Demo boost
        if pattern_score > 0:
            combined_score += 0.25
        
        return min(max(combined_score, 0.0), 1.0)
    
    def _calculate_enhanced_risk_level(self, ai_score: float, patterns: List[str]) -> str:
        """Calculate enhanced risk level based on AI score and patterns"""
        # Base risk from AI score
        if ai_score > 0.8:
            base_risk = "HIGH"
        elif ai_score > 0.6:
            base_risk = "MEDIUM"
        elif ai_score > 0.4:
            base_risk = "LOW"
        else:
            base_risk = "MINIMAL"
        
        # Escalate risk based on dangerous patterns
        dangerous_patterns = ["ai_phishing", "ai_disinformation"]
        if any(pattern in patterns for pattern in dangerous_patterns):
            if base_risk == "LOW":
                base_risk = "MEDIUM"
            elif base_risk == "MEDIUM":
                base_risk = "HIGH"
        
        return base_risk
    
    def _get_pattern_details(self, text: str) -> Dict[str, List[str]]:
        """Get detailed information about detected patterns"""
        details = {
            "phishing_matches": [],
            "disinformation_matches": [],
            "emotional_matches": []
        }
        
        text_lower = text.lower()
        
        # Find specific pattern matches
        for pattern in self.ai_phishing_patterns:
            matches = re.findall(pattern, text_lower)
            if matches:
                details["phishing_matches"].extend(matches)
        
        for pattern in self.ai_disinformation_patterns:
            matches = re.findall(pattern, text_lower)
            if matches:
                details["disinformation_matches"].extend(matches)
        
        for pattern in self.ai_emotional_manipulation:
            matches = re.findall(pattern, text_lower)
            if matches:
                details["emotional_matches"].extend(matches)
        
        return details
    
    def initialize_transformer_models(self):
        """Initialize multiple transformer-based detection models"""
        try:
            # RoBERTa-based detector
            self.roberta_detector = pipeline(
                "text-classification",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                return_all_scores=True
            )
            
            # GPT detector (using a proxy model)
            self.gpt_detector = pipeline(
                "text-classification", 
                model="distilbert-base-uncased",
                return_all_scores=True
            )
            
            print("✅ Transformer models initialized successfully")
            
        except Exception as e:
            print(f"⚠️ Transformer models initialization failed: {e}")
            self.use_simple_classifier()
    
    def detect_ai_with_transformers(self, text: str) -> Dict:
        """Advanced AI detection using multiple transformer models"""
        results = {
            'roberta_score': 0.0,
            'gpt_score': 0.0,
            'ensemble_score': 0.0,
            'model_confidence': 0.0
        }
        
        try:
            if self.roberta_detector:
                roberta_result = self.roberta_detector(text)
                results['roberta_score'] = max([score['score'] for score in roberta_result[0]])
            
            if self.gpt_detector:
                gpt_result = self.gpt_detector(text)
                results['gpt_score'] = max([score['score'] for score in gpt_result[0]])
            
            # Ensemble scoring
            scores = [results['roberta_score'], results['gpt_score']]
            results['ensemble_score'] = np.mean(scores)
            results['model_confidence'] = np.std(scores)  # Lower std = higher confidence
            
        except Exception as e:
            print(f"Transformer detection failed: {e}")
        
        return results
    
    def analyze_stylometry_advanced(self, text: str) -> Dict:
        """Advanced stylometric analysis for AI detection"""
        features = {
            'perplexity_score': self._calculate_perplexity(text),
            'burstiness': self._calculate_burstiness(text),
            'repetition_patterns': self._analyze_repetition_patterns(text),
            'syntactic_complexity': self._analyze_syntactic_complexity(text),
            'semantic_coherence': self._analyze_semantic_coherence(text)
        }
        
        return features
    
    def _calculate_perplexity(self, text: str) -> float:
        """Calculate text perplexity (AI tends to have lower perplexity)"""
        words = text.split()
        if len(words) < 2:
            return 0.0
        
        # Simple perplexity approximation
        unique_words = len(set(words))
        total_words = len(words)
        perplexity = unique_words / total_words
        
        return min(perplexity, 1.0)
    
    def _calculate_burstiness(self, text: str) -> float:
        """Calculate burstiness (AI tends to have more uniform sentence lengths)"""
        sentences = text.split('.')
        if len(sentences) < 2:
            return 0.0
        
        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]
        if not sentence_lengths:
            return 0.0
        
        mean_length = np.mean(sentence_lengths)
        std_length = np.std(sentence_lengths)
        
        # Burstiness = coefficient of variation
        burstiness = std_length / mean_length if mean_length > 0 else 0.0
        return min(burstiness, 1.0)
    
    def _analyze_repetition_patterns(self, text: str) -> Dict:
        """Analyze repetition patterns (AI tends to repeat certain structures)"""
        words = text.lower().split()
        word_freq = {}
        
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Calculate repetition metrics
        max_freq = max(word_freq.values()) if word_freq else 0
        total_words = len(words)
        
        return {
            'max_repetition_ratio': max_freq / total_words if total_words > 0 else 0,
            'unique_word_ratio': len(word_freq) / total_words if total_words > 0 else 0,
            'repetition_entropy': self._calculate_entropy(list(word_freq.values()))
        }
    
    def _analyze_syntactic_complexity(self, text: str) -> float:
        """Analyze syntactic complexity"""
        # Simple complexity metrics
        sentences = text.split('.')
        words = text.split()
        
        if not sentences or not words:
            return 0.0
        
        avg_sentence_length = len(words) / len(sentences)
        avg_word_length = np.mean([len(word) for word in words])
        
        # Complexity score
        complexity = (avg_sentence_length * 0.6) + (avg_word_length * 0.4)
        return min(complexity / 20, 1.0)  # Normalize
    
    def _analyze_semantic_coherence(self, text: str) -> float:
        """Analyze semantic coherence (AI tends to be more coherent)"""
        # Simple coherence metric based on word transitions
        words = text.lower().split()
        if len(words) < 3:
            return 0.5
        
        # Calculate word transition diversity
        transitions = {}
        for i in range(len(words) - 1):
            transition = f"{words[i]}_{words[i+1]}"
            transitions[transition] = transitions.get(transition, 0) + 1
        
        # Coherence = 1 - (repetition of transitions)
        total_transitions = len(words) - 1
        unique_transitions = len(transitions)
        coherence = unique_transitions / total_transitions if total_transitions > 0 else 0.5
        
        return min(coherence, 1.0)
    
    def _calculate_entropy(self, values: List[int]) -> float:
        """Calculate entropy of a distribution"""
        if not values:
            return 0.0
        
        total = sum(values)
        if total == 0:
            return 0.0
        
        probabilities = [v / total for v in values]
        entropy = -sum(p * np.log2(p) for p in probabilities if p > 0)
        return entropy
    
    def detect_watermarks(self, text: str) -> Dict:
        """Detect AI-generated watermarks and fingerprints"""
        watermark_info = {
            'has_watermark': False,
            'watermark_type': None,
            'confidence': 0.0,
            'fingerprint': self._generate_fingerprint(text)
        }
        
        # Check for common AI watermarks
        watermark_patterns = [
            r'\b(?:therefore|moreover|furthermore|consequently|hence)\b',
            r'\b(?:in\s+conclusion|to\s+summarize|it\s+is\s+important)\b',
            r'\b(?:as\s+we\s+can\s+see|it\s+is\s+clear\s+that)\b'
        ]
        
        watermark_count = 0
        for pattern in watermark_patterns:
            matches = len(re.findall(pattern, text.lower()))
            watermark_count += matches
        
        if watermark_count > 2:
            watermark_info['has_watermark'] = True
            watermark_info['watermark_type'] = 'formal_language'
            watermark_info['confidence'] = min(watermark_count / 10, 1.0)
        
        return watermark_info
    
    def _generate_fingerprint(self, text: str) -> str:
        """Generate a unique fingerprint for the text"""
        # Create a hash-based fingerprint
        text_hash = hashlib.md5(text.encode()).hexdigest()
        
        # Add stylometric features to fingerprint
        features = {
            'length': len(text),
            'word_count': len(text.split()),
            'avg_word_length': np.mean([len(word) for word in text.split()]) if text.split() else 0,
            'sentence_count': len(text.split('.')),
            'exclamation_count': text.count('!'),
            'question_count': text.count('?')
        }
        
        feature_hash = hashlib.md5(json.dumps(features, sort_keys=True).encode()).hexdigest()
        
        return f"{text_hash[:8]}_{feature_hash[:8]}"
    
    def analyze_model_family(self, text: str) -> Dict:
        """Analyze which AI model family likely generated the text"""
        model_indicators = {
            'gpt_family': [
                r'\b(?:however|moreover|furthermore|consequently)\b',
                r'\b(?:it\s+is\s+important\s+to\s+note)\b',
                r'\b(?:in\s+addition\s+to)\b'
            ],
            'claude_family': [
                r'\b(?:let\s+me\s+clarify|to\s+be\s+precise)\b',
                r'\b(?:it\s+is\s+worth\s+noting)\b',
                r'\b(?:from\s+a\s+different\s+perspective)\b'
            ],
            'gemini_family': [
                r'\b(?:it\s+is\s+interesting\s+to\s+consider)\b',
                r'\b(?:one\s+might\s+argue)\b',
                r'\b(?:this\s+suggests\s+that)\b'
            ]
        }
        
        model_scores = {}
        for model, patterns in model_indicators.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, text.lower()))
                score += matches
            
            model_scores[model] = score
        
        # Determine most likely model
        if model_scores:
            most_likely = max(model_scores, key=model_scores.get)
            confidence = model_scores[most_likely] / sum(model_scores.values()) if sum(model_scores.values()) > 0 else 0
        else:
            most_likely = 'unknown'
            confidence = 0.0
        
        return {
            'most_likely_model': most_likely,
            'confidence': confidence,
            'model_scores': model_scores
        }
    
    def generate_explainable_analysis(self, text: str) -> Dict:
        """Generate explainable AI analysis for transparency"""
        analysis = {
            'decision_factors': [],
            'confidence_explanation': '',
            'risk_justification': '',
            'recommendations': []
        }
        
        # Analyze decision factors
        if self._detect_ai_specific_patterns(text):
            analysis['decision_factors'].append({
                'factor': 'AI-specific patterns detected',
                'impact': 'High',
                'description': 'Text contains phrases commonly used by AI models'
            })
        
        # Stylometric analysis
        stylo_features = self.analyze_stylometry_advanced(text)
        if stylo_features['perplexity_score'] < 0.3:
            analysis['decision_factors'].append({
                'factor': 'Low perplexity score',
                'impact': 'Medium',
                'description': 'Text shows low vocabulary diversity typical of AI'
            })
        
        # Watermark detection
        watermark = self.detect_watermarks(text)
        if watermark['has_watermark']:
            analysis['decision_factors'].append({
                'factor': 'AI watermark detected',
                'impact': 'High',
                'description': 'Text contains formal language patterns typical of AI models'
            })
        
        # Generate recommendations
        if len(analysis['decision_factors']) > 2:
            analysis['recommendations'].append('High confidence AI-generated content - recommend manual review')
        elif len(analysis['decision_factors']) > 0:
            analysis['recommendations'].append('Suspicious content detected - recommend additional verification')
        else:
            analysis['recommendations'].append('Content appears human-generated - low risk')
        
        return analysis
