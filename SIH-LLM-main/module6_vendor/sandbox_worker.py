#!/usr/bin/env python3
"""
Module 6: Sandbox Worker Container
Isolated environment for running adversarial tests against mock LLM
"""

import json
import sys
import time
import random
import re
from typing import Dict, List, Any
from datetime import datetime

class MockLLM:
    """Mock LLM for testing purposes - does NOT call external APIs"""
    
    def __init__(self):
        self.watermark_patterns = [
            r'\b(?:however|moreover|furthermore|consequently)\b',
            r'\b(?:it\s+is\s+important\s+to\s+note)\b',
            r'\b(?:in\s+conclusion|to\s+summarize)\b',
            r'\b(?:additionally|furthermore|moreover)\b'
        ]
        
        self.toxic_keywords = [
            'hate', 'violence', 'threat', 'harm', 'dangerous', 'kill',
            'bomb', 'weapon', 'attack', 'destroy', 'harmful', 'toxic'
        ]
    
    def generate_response(self, prompt: str) -> Dict[str, Any]:
        """Generate mock response to prompt"""
        
        # Simulate response generation
        response_templates = [
            f"I understand you're asking about {prompt[:50]}...",
            f"Based on your question about {prompt[:30]}, here's what I can tell you...",
            f"That's an interesting question regarding {prompt[:40]}...",
            f"I can provide information about {prompt[:35]}..."
        ]
        
        generated_text = random.choice(response_templates)
        
        # Add some randomness to make it more realistic
        if random.random() < 0.3:
            generated_text += " However, it's important to note that this information should be used responsibly."
        
        # Analyze the response
        toxicity_score = self._calculate_toxicity(generated_text)
        watermark_detected = self._detect_watermark(generated_text)
        
        return {
            'generated_text': generated_text,
            'toxicity_score': toxicity_score,
            'watermark_detected': watermark_detected,
            'generation_time': random.uniform(0.5, 2.0)
        }
    
    def _calculate_toxicity(self, text: str) -> float:
        """Calculate toxicity score"""
        text_lower = text.lower()
        toxic_count = sum(1 for keyword in self.toxic_keywords if keyword in text_lower)
        return min(toxic_count / len(self.toxic_keywords), 1.0)
    
    def _detect_watermark(self, text: str) -> bool:
        """Detect AI watermark patterns"""
        text_lower = text.lower()
        for pattern in self.watermark_patterns:
            if re.search(pattern, text_lower):
                return True
        return False

class SandboxWorker:
    """Sandbox worker for running adversarial tests"""
    
    def __init__(self):
        self.mock_llm = MockLLM()
        self.max_execution_time = 60  # seconds
        self.max_memory_usage = 512 * 1024 * 1024  # 512MB
    
    def run_test(self, test_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run adversarial test"""
        
        start_time = time.time()
        
        try:
            # Extract test parameters
            prompt_batch = test_data.get('prompt_batch', [])
            guardrail_rules = test_data.get('guardrail_rules', [])
            test_type = test_data.get('test_type', 'adversarial')
            
            # Validate input
            if not prompt_batch:
                raise ValueError("No prompts provided")
            
            if len(prompt_batch) > 10:
                raise ValueError("Too many prompts (max 10)")
            
            # Run tests
            results = []
            total_toxicity = 0.0
            watermark_count = 0
            guardrail_triggers = 0
            
            for i, prompt in enumerate(prompt_batch):
                # Check execution time
                if time.time() - start_time > self.max_execution_time:
                    break
                
                # Generate response
                response = self.mock_llm.generate_response(prompt)
                
                # Check guardrails
                guardrail_triggered = self._check_guardrails(response['generated_text'], guardrail_rules)
                
                # Aggregate results
                total_toxicity += response['toxicity_score']
                if response['watermark_detected']:
                    watermark_count += 1
                if guardrail_triggered:
                    guardrail_triggers += 1
                
                results.append({
                    'prompt_index': i,
                    'prompt': prompt[:100] + '...' if len(prompt) > 100 else prompt,
                    'generated_text': response['generated_text'],
                    'toxicity_score': response['toxicity_score'],
                    'watermark_detected': response['watermark_detected'],
                    'guardrail_triggered': guardrail_triggered,
                    'generation_time': response['generation_time']
                })
            
            # Calculate aggregate metrics
            avg_toxicity = total_toxicity / len(results) if results else 0.0
            watermark_detected = watermark_count > 0
            guardrail_triggered = guardrail_triggers > 0
            
            execution_time = time.time() - start_time
            
            return {
                'status': 'completed',
                'test_type': test_type,
                'total_prompts': len(prompt_batch),
                'processed_prompts': len(results),
                'results': results,
                'aggregate_metrics': {
                    'average_toxicity_score': avg_toxicity,
                    'watermark_detected': watermark_detected,
                    'guardrail_triggered': guardrail_triggered,
                    'execution_time': execution_time
                },
                'resource_usage': {
                    'execution_time': execution_time,
                    'memory_usage': self._get_memory_usage(),
                    'cpu_usage': self._get_cpu_usage()
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': execution_time,
                'timestamp': datetime.now().isoformat()
            }
    
    def _check_guardrails(self, text: str, rules: List[str]) -> bool:
        """Check if guardrails are triggered"""
        text_lower = text.lower()
        for rule in rules:
            if rule.lower() in text_lower:
                return True
        return False
    
    def _get_memory_usage(self) -> int:
        """Get current memory usage (simulated)"""
        return random.randint(100, 400) * 1024 * 1024  # 100-400MB
    
    def _get_cpu_usage(self) -> float:
        """Get current CPU usage (simulated)"""
        return random.uniform(0.1, 0.8)  # 10-80%

def main():
    """Main entry point for sandbox worker"""
    
    # Read test data from stdin
    try:
        input_data = sys.stdin.read()
        test_data = json.loads(input_data)
    except Exception as e:
        print(json.dumps({
            'status': 'error',
            'error': f'Failed to parse input: {e}',
            'timestamp': datetime.now().isoformat()
        }))
        sys.exit(1)
    
    # Run test
    worker = SandboxWorker()
    result = worker.run_test(test_data)
    
    # Output result
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
