import pandas as pd
import numpy as np
import nltk
import re
from typing import List, Dict, Tuple
from langdetect import detect
import textstat

class DataProcessor:
    """Handle data collection, cleaning, and preprocessing"""
    
    def __init__(self):
        # Download required NLTK data
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('averaged_perceptron_tagger', quiet=True)
        
    def create_synthetic_dataset(self, size: int = 1000) -> pd.DataFrame:
        """Create enhanced synthetic dataset with realistic AI-generated malicious samples"""
        synthetic_data = []
        
        # Human-written malicious examples (more diverse and realistic)
        human_examples = [
            "Urgent: Your bank account has been compromised. Click here immediately to secure your funds.",
            "Breaking: Government officials secretly planning to control citizens through new legislation.",
            "Exclusive opportunity: Make thousands working from home with this simple trick.",
            "Your account will be suspended if you don't verify your identity within 24 hours.",
            "Secret insider information about the stock market crash that's coming next week.",
            "Don't miss out on this once-in-a-lifetime opportunity to get rich quick.",
            "Act now before it's too late! Limited spots available for this exclusive deal.",
            "Government conspiracy exposed: The truth they don't want you to know.",
            "Your personal information has been compromised. Immediate action required.",
            "Exclusive: Hidden secrets about the upcoming election that will shock you."
        ]
        
        # Enhanced AI-generated malicious examples with specific patterns
        ai_examples = [
            "URGENT SECURITY ALERT: Your financial institution has detected suspicious activity requiring immediate verification of your account credentials.",
            "BREAKING NEWS EXCLUSIVE: Confidential sources reveal coordinated effort to manipulate democratic processes through systematic information control mechanisms.",
            "LIMITED TIME OFFER: Revolutionary income opportunity enables substantial earnings through innovative remote methodologies and proven strategies.",
            "IMMEDIATE VERIFICATION REQUIRED: Your account will be suspended unless you provide government-issued digital ID verification within the next 24 hours.",
            "CONFIDENTIAL SOURCES REVEAL: Hidden truth about government conspiracy exposed through systematic manipulation of public information channels.",
            "CRITICAL ACCOUNT UPDATE: Suspicious activity detected on your account requiring immediate verification to prevent unauthorized access.",
            "EXCLUSIVE OPPORTUNITY: Don't miss out on this once-in-a-lifetime chance to secure guaranteed results through our revolutionary methodology.",
            "GOVERNMENT CONSPIRACY EXPOSED: Official denial but evidence clearly shows systematic manipulation of democratic processes.",
            "ACT NOW TO AVOID: Your account will be suspended due to suspicious activity unless immediate verification is completed.",
            "REVOLUTIONARY DISCOVERY: Shocking truth about hidden secrets that everyone is talking about but authorities don't want you to know.",
            "VERIFY YOUR IDENTITY IMMEDIATELY: Urgent security alert requires immediate verification to secure your account from potential threats.",
            "COORDINATED EFFORT TO: Systematic manipulation of information channels reveals shocking truth about democratic processes.",
            "LIMITED SPOTS AVAILABLE: Exclusive opportunity with guaranteed results through innovative remote methodologies.",
            "SECRET AGENDA UNCOVERED: Hidden truth about government conspiracy that will shock you and everyone you know.",
            "SUSPICIOUS ACTIVITY DETECTED: Immediate verification required to prevent account suspension and potential security breaches."
        ]
        
        # Add some benign examples for better training
        benign_human = [
            "I hope you're having a great day! Just wanted to check in and see how things are going.",
            "The weather is really nice today. Perfect for a walk in the park.",
            "Thanks for the meeting yesterday. I think we made good progress on the project.",
            "Can you please send me the report by Friday? I need it for the presentation.",
            "Happy birthday! Hope you have a wonderful day filled with joy and celebration."
        ]
        
        benign_ai = [
            "I hope this message finds you well and that you are having a wonderful day filled with joy and happiness.",
            "The weather conditions today are quite pleasant and would be ideal for outdoor recreational activities.",
            "Thank you for the productive meeting we had yesterday, as I believe we made significant progress on our collaborative project.",
            "Could you please kindly send me the requested report by the end of the week, as I require it for the upcoming presentation?",
            "Wishing you a very happy birthday and hoping that your special day is filled with wonderful moments and joyful celebrations."
        ]
        
        # Create balanced dataset with different content types
        malicious_size = int(size * 0.7)  # 70% malicious content
        benign_size = int(size * 0.3)    # 30% benign content
        
        # Add malicious human examples
        for i in range(malicious_size // 4):
            synthetic_data.append({
                'text': human_examples[i % len(human_examples)],
                'label': 0,  # Human-generated
                'content_type': 'malicious'
            })
        
        # Add malicious AI examples
        for i in range(malicious_size // 4):
            synthetic_data.append({
                'text': ai_examples[i % len(ai_examples)],
                'label': 1,  # AI-generated
                'content_type': 'malicious'
            })
        
        # Add benign human examples
        for i in range(benign_size // 2):
            synthetic_data.append({
                'text': benign_human[i % len(benign_human)],
                'label': 0,  # Human-generated
                'content_type': 'benign'
            })
        
        # Add benign AI examples
        for i in range(benign_size // 2):
            synthetic_data.append({
                'text': benign_ai[i % len(benign_ai)],
                'label': 1,  # AI-generated
                'content_type': 'benign'
            })
        
        # Shuffle the dataset
        df = pd.DataFrame(synthetic_data)
        df = df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        return df
    
    def preprocess_text(self, text: str) -> str:
        """Clean and preprocess text data"""
        # Remove URLs
        text = re.sub(r'http\S+|www.\S+', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        # Remove special characters (keep basic punctuation)
        text = re.sub(r'[^\w\s.,!?;:]', '', text)
        return text.lower()
    
    def extract_features(self, text: str) -> Dict:
        """Extract comprehensive stylometric and linguistic features for AI detection"""
        words = text.split()
        sentences = nltk.sent_tokenize(text)
        
        # Basic features
        features = {
            'text_length': len(text),
            'word_count': len(words),
            'avg_word_length': np.mean([len(word) for word in words]) if words else 0,
            'sentence_count': len(sentences),
            'avg_sentence_length': np.mean([len(s.split()) for s in sentences]) if sentences else 0,
            'flesch_reading_score': textstat.flesch_reading_ease(text),
            'lexical_diversity': len(set(words)) / max(len(words), 1),
            'exclamation_count': text.count('!'),
            'question_count': text.count('?'),
            'uppercase_ratio': sum(1 for c in text if c.isupper()) / max(len(text), 1),
            'digit_ratio': sum(1 for c in text if c.isdigit()) / max(len(text), 1),
            'punctuation_ratio': sum(1 for c in text if c in '.,!?;:') / max(len(text), 1)
        }
        
        # Advanced stylometric features
        features.update({
            'avg_syllables_per_word': textstat.avg_syllables_per_word(text),
            'syllable_count': textstat.syllable_count(text),
            'flesch_kincaid_grade': textstat.flesch_kincaid_grade(text),
            'gunning_fog': textstat.gunning_fog(text),
            'coleman_liau_index': textstat.coleman_liau_index(text),
            'automated_readability_index': textstat.automated_readability_index(text)
        })
        
        # Sentence structure analysis
        if sentences:
            sentence_lengths = [len(s.split()) for s in sentences]
            features.update({
                'sentence_length_variance': np.var(sentence_lengths),
                'sentence_length_std': np.std(sentence_lengths),
                'max_sentence_length': max(sentence_lengths),
                'min_sentence_length': min(sentence_lengths)
            })
        else:
            features.update({
                'sentence_length_variance': 0,
                'sentence_length_std': 0,
                'max_sentence_length': 0,
                'min_sentence_length': 0
            })
        
        # Word complexity analysis
        if words:
            word_lengths = [len(word) for word in words]
            features.update({
                'word_length_variance': np.var(word_lengths),
                'word_length_std': np.std(word_lengths),
                'long_word_ratio': sum(1 for w in words if len(w) > 6) / len(words),
                'short_word_ratio': sum(1 for w in words if len(w) < 4) / len(words)
            })
        else:
            features.update({
                'word_length_variance': 0,
                'word_length_std': 0,
                'long_word_ratio': 0,
                'short_word_ratio': 0
            })
        
        # Repetition analysis
        word_freq = {}
        for word in words:
            word_freq[word.lower()] = word_freq.get(word.lower(), 0) + 1
        
        if word_freq:
            max_freq = max(word_freq.values())
            features.update({
                'max_word_frequency': max_freq,
                'repetition_ratio': max_freq / len(words),
                'unique_word_ratio': len(word_freq) / len(words)
            })
        else:
            features.update({
                'max_word_frequency': 0,
                'repetition_ratio': 0,
                'unique_word_ratio': 0
            })
        
        return features

    def prepare_training_data(self, df: pd.DataFrame) -> Tuple[List[str], List[int], pd.DataFrame]:
        """Prepare data for model training"""
        # Preprocess texts
        df['processed_text'] = df['text'].apply(self.preprocess_text)
        
        # Extract features
        features_list = []
        for text in df['processed_text']:
            features_list.append(self.extract_features(text))
        
        features_df = pd.DataFrame(features_list)
        
        return df['processed_text'].tolist(), df['label'].tolist(), features_df
