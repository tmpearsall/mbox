#!/usr/bin/env python3
"""
Transformer-Based Entity Extraction
Using pre-trained transformer models (BERT, RoBERTa) for Named Entity Recognition
"""

import re
import json
from collections import defaultdict
from typing import Dict, List, Set, Tuple
import warnings
warnings.filterwarnings('ignore')

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Warning: transformers library not available")


class TransformerEntityExtractor:
    """
    Advanced entity extraction using transformer models
    - BERT-based NER models
    - Token classification
    - Contextual embeddings
    - Transfer learning from large-scale pre-training
    """
    
    def __init__(self, text: str, model_name: str = "dslim/bert-base-NER"):
        self.text = text
        self.model_name = model_name
        self.entities = {
            'people': set(),
            'organizations': set(),
            'locations': set(),
            'miscellaneous': set(),
            'money': set(),
            'percentages': set(),
            'dates': set(),
            'products': set(),
            'email_addresses': set(),
            'urls': set()
        }
        
        # Initialize the NER pipeline
        self.ner_pipeline = None
        self._initialize_pipeline()
        
    def _initialize_pipeline(self):
        """Initialize the transformer NER pipeline"""
        if not TRANSFORMERS_AVAILABLE:
            print("ERROR: transformers library not available")
            return
        
        try:
            print(f"Loading transformer model: {self.model_name}")
            print("This may take a moment on first run...")
            
            # Try to load the model
            self.ner_pipeline = pipeline(
                "ner",
                model=self.model_name,
                aggregation_strategy="simple",
                device=-1  # Use CPU
            )
            print("✓ Model loaded successfully!\n")
            
        except Exception as e:
            print(f"Warning: Could not load model {self.model_name}")
            print(f"Error: {e}")
            print("Falling back to alternative extraction methods...\n")
            self.ner_pipeline = None
    
    def extract_all(self) -> Dict[str, List[str]]:
        """Run all extraction methods"""
        print("Extracting entities using transformer-based NER...")
        
        if self.ner_pipeline:
            self._extract_with_transformers()
        else:
            print("Note: Using fallback extraction methods")
        
        # Supplement with pattern-based extraction
        self._extract_monetary_values()
        self._extract_percentages()
        self._extract_dates()
        self._extract_contact_info()
        
        self._clean_and_deduplicate()
        
        return self.get_results()
    
    def _extract_with_transformers(self):
        """
        Extract entities using transformer model
        This uses BERT-based token classification
        """
        print("Running transformer model inference...")
        
        # Split text into chunks (transformers have token limits)
        max_length = 512
        sentences = self._split_into_sentences(self.text)
        
        # Process each sentence
        for i, sentence in enumerate(sentences):
            if len(sentence.strip()) < 10:
                continue
            
            if i % 50 == 0 and i > 0:
                print(f"  Processed {i}/{len(sentences)} sentences...")
            
            try:
                # Run NER on the sentence
                ner_results = self.ner_pipeline(sentence)
                
                # Process results
                for entity in ner_results:
                    entity_text = entity['word'].strip()
                    entity_type = entity['entity_group']
                    confidence = entity.get('score', 0)
                    
                    # Only keep high-confidence predictions
                    if confidence < 0.7:
                        continue
                    
                    # Map entity types to our categories
                    if entity_type in ['PER', 'PERSON']:
                        self.entities['people'].add(entity_text)
                    elif entity_type in ['ORG', 'ORGANIZATION']:
                        self.entities['organizations'].add(entity_text)
                    elif entity_type in ['LOC', 'LOCATION', 'GPE']:
                        self.entities['locations'].add(entity_text)
                    elif entity_type in ['MISC', 'MISCELLANEOUS']:
                        self.entities['miscellaneous'].add(entity_text)
                    
            except Exception as e:
                # Continue on error
                continue
        
        print(f"✓ Processed {len(sentences)} sentences with transformer model\n")
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+\s+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 10]
    
    def _extract_monetary_values(self):
        """Extract money mentions using patterns"""
        patterns = [
            r'\$\d+(?:,\d{3})*(?:\.\d+)?\s*(?:million|billion|M|B|mn|bn)?',
            r'\d+(?:,\d{3})*(?:\.\d+)?\s+(?:million|billion)\s+dollars?'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            self.entities['money'].update(matches)
    
    def _extract_percentages(self):
        """Extract percentage values"""
        pattern = r'\d+(?:\.\d+)?%'
        self.entities['percentages'].update(re.findall(pattern, self.text))
    
    def _extract_dates(self):
        """Extract dates using multiple patterns"""
        patterns = [
            r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}',
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2},?\s+\d{4}',
            r'\b\d{4}\b',
            r'Q[1-4]\s+\d{4}',
            r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            self.entities['dates'].update(matches)
    
    def _extract_contact_info(self):
        """Extract emails and URLs"""
        # Email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.entities['email_addresses'].update(re.findall(email_pattern, self.text))
        
        # URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        self.entities['urls'].update(re.findall(url_pattern, self.text))
    
    def _clean_and_deduplicate(self):
        """Clean and deduplicate extracted entities"""
        
        # Remove very short entities
        for category in ['people', 'organizations', 'locations', 'miscellaneous', 'products']:
            self.entities[category] = {
                e for e in self.entities[category]
                if len(e) > 2 and not e.isdigit()
            }
        
        # Remove common false positives
        false_positives = {
            'The', 'A', 'An', 'This', 'That', 'These', 'Those',
            '##', '#', '/', '-', '_', '|'
        }
        
        for category in self.entities:
            self.entities[category] = {
                e for e in self.entities[category]
                if e not in false_positives and not e.startswith('##')
            }
        
        # Clean up BERT subword tokens (starting with ##)
        for category in self.entities:
            cleaned = set()
            for entity in self.entities[category]:
                # Remove ## prefix from BERT tokens
                cleaned_entity = entity.replace('##', '')
                if cleaned_entity:
                    cleaned.add(cleaned_entity)
            self.entities[category] = cleaned
    
    def get_results(self) -> Dict[str, List[str]]:
        """Return results as sorted lists"""
        return {
            category: sorted(list(items))
            for category, items in self.entities.items()
            if items
        }
    
    def get_statistics(self) -> Dict:
        """Get statistics about extracted entities"""
        results = self.get_results()
        return {
            'total_entities': sum(len(items) for items in results.values()),
            'entities_by_category': {
                category: len(items)
                for category, items in results.items()
            },
            'unique_categories': len(results),
            'model_used': self.model_name if self.ner_pipeline else 'Fallback methods'
        }
    
    def export_to_json(self, filepath: str):
        """Export results to JSON file"""
        results = self.get_results()
        stats = self.get_statistics()
        
        output = {
            'metadata': {
                'model': stats['model_used'],
                'total_entities': stats['total_entities'],
                'categories': stats['unique_categories']
            },
            'entities': results
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
    
    def print_results(self):
        """Print formatted results"""
        results = self.get_results()
        stats = self.get_statistics()
        
        print("=" * 80)
        print("TRANSFORMER-BASED ENTITY EXTRACTION RESULTS")
        print("=" * 80)
        print(f"\nModel: {stats['model_used']}")
        print(f"Total entities extracted: {stats['total_entities']}")
        print(f"Active categories: {stats['unique_categories']}")
        
        print("\n" + "=" * 80)
        print("TRANSFORMER APPROACH:")
        print("=" * 80)
        print("  • Pre-trained BERT model fine-tuned on NER tasks")
        print("  • Token-level classification using contextual embeddings")
        print("  • Bidirectional context understanding")
        print("  • Transfer learning from massive text corpora")
        print("  • Attention mechanisms for entity boundary detection")
        print("  • Sub-word tokenization (handles rare/unknown words)")
        
        print("\n" + "=" * 80)
        print("ADVANTAGES OVER TRADITIONAL NLP:")
        print("=" * 80)
        print("  • Understands context (e.g., 'Apple' company vs 'apple' fruit)")
        print("  • Handles ambiguous entities better")
        print("  • Works with unseen words through subword tokens")
        print("  • Learned from billions of words of text")
        print("  • Captures long-range dependencies")
        
        print("\n" + "=" * 80)
        print("EXTRACTED ENTITIES:")
        print("=" * 80)
        
        for category, items in results.items():
            print(f"\n{category.upper().replace('_', ' ')} ({len(items)}):")
            print("-" * 60)
            display_count = min(30, len(items))
            for item in items[:display_count]:
                print(f"  • {item}")
            if len(items) > display_count:
                print(f"  ... and {len(items) - display_count} more")


def compare_approaches():
    """Compare transformer vs traditional NLP approaches"""
    
    print("\n" + "=" * 80)
    print("COMPARISON: TRANSFORMERS vs TRADITIONAL NLP")
    print("=" * 80)
    
    comparison = """
    
TRADITIONAL NLP (Rule-based + Statistical):
  ✓ Fast and lightweight
  ✓ Interpretable rules
  ✓ Works offline without model downloads
  ✗ Limited context understanding
  ✗ Struggles with ambiguity
  ✗ Requires extensive feature engineering
  ✗ Poor generalization to new domains

TRANSFORMER-BASED (Deep Learning):
  ✓ Deep contextual understanding
  ✓ Handles ambiguity well
  ✓ Generalizes to new text
  ✓ State-of-the-art accuracy
  ✓ Pre-trained on massive datasets
  ✗ Slower inference time
  ✗ Requires more compute resources
  ✗ Needs model download (100-500MB)
  ✗ Less interpretable ("black box")

BEST USE CASES:
  • Traditional NLP: Quick analysis, resource-constrained, offline use
  • Transformers: Maximum accuracy, complex text, production systems
    """
    
    print(comparison)


def main():
    """Main execution function"""
    
    print("Reading document...")
    # Read the RTF file
    with open('/mnt/user-data/uploads/Elon_Musk_s_Lawsuit_Against_OpenAI_Is_Going_to_Trial.rtf', 'rb') as f:
        content = f.read().decode('utf-8', errors='ignore')
    
    # Simple RTF to text conversion
    print("Converting RTF to plain text...")
    text = re.sub(r'\{[^}]*\}', '', content)
    text = re.sub(r'\\[a-z]+\d*\s?', ' ', text)
    text = re.sub(r'[{}\\]', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    print("\n" + "=" * 80)
    print("INITIALIZING TRANSFORMER-BASED ENTITY EXTRACTOR")
    print("=" * 80)
    print()
    
    # Available models (from fast to accurate):
    # "dslim/bert-base-NER" - Fast, good balance
    # "dbmdz/bert-large-cased-finetuned-conll03-english" - More accurate
    # "Jean-Baptiste/roberta-large-ner-english" - RoBERTa variant
    
    try:
        extractor = TransformerEntityExtractor(text, model_name="dslim/bert-base-NER")
        results = extractor.extract_all()
        
        # Print results
        print()
        extractor.print_results()
        
        # Export to JSON
        output_path = '/home/claude/transformer_extracted_entities.json'
        extractor.export_to_json(output_path)
        
        print("\n" + "=" * 80)
        print(f"Results exported to: {output_path}")
        print("=" * 80)
        
        # Print statistics
        stats = extractor.get_statistics()
        print("\nDETAILED STATISTICS:")
        print("-" * 40)
        for category, count in sorted(stats['entities_by_category'].items(), 
                                       key=lambda x: x[1], reverse=True):
            print(f"{category:20s}: {count:4d}")
        
        # Show comparison
        compare_approaches()
        
    except Exception as e:
        print(f"\nError during extraction: {e}")
        print("\nThis might be due to:")
        print("  1. Network restrictions preventing model download")
        print("  2. Insufficient memory")
        print("  3. Missing dependencies")
        print("\nPlease ensure network access or use pre-downloaded models.")


if __name__ == "__main__":
    main()
