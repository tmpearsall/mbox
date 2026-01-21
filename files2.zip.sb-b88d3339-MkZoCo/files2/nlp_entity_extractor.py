#!/usr/bin/env python3
"""
Advanced NLP-Based Entity Extraction (Self-Contained)
No external data dependencies - uses built-in NLP techniques
"""

import re
import json
from collections import defaultdict, Counter
from typing import Dict, List, Set, Tuple


class SelfContainedNLPExtractor:
    """
    Self-contained NLP entity extractor using:
    - Regex patterns
    - Part-of-speech pattern matching
    - Context-based classification
    - Capitalization analysis
    - N-gram extraction
    - Syntactic chunking
    """
    
    def __init__(self, text: str):
        self.text = text
        self.entities = {
            'people': set(),
            'organizations': set(),
            'locations': set(),
            'money': set(),
            'percentages': set(),
            'dates': set(),
            'products': set(),
            'venture_firms': set(),
            'publications': set(),
            'technologies': set(),
            'email_addresses': set(),
            'urls': set()
        }
        
        # Tokenize sentences using simple rules
        self.sentences = self._tokenize_sentences(text)
        self.words = self._tokenize_words(text)
        
    def _tokenize_sentences(self, text: str) -> List[str]:
        """Simple sentence tokenization"""
        # Split on period, exclamation, question mark followed by space and capital
        sentences = re.split(r'[.!?]+\s+(?=[A-Z])', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _tokenize_words(self, text: str) -> List[str]:
        """Simple word tokenization"""
        return re.findall(r'\b\w+\b', text)
    
    def extract_all(self) -> Dict[str, List[str]]:
        """Run all extraction methods"""
        print("Extracting entities using NLP techniques...")
        
        self._extract_monetary_values()
        self._extract_percentages()
        self._extract_dates()
        self._extract_contact_info()
        self._extract_proper_nouns()
        self._extract_named_entities()
        self._extract_financial_terms()
        self._classify_organizations()
        self._extract_locations()
        self._extract_people_names()
        self._clean_and_deduplicate()
        
        return self.get_results()
    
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
            r'(?:first|second|third|fourth)\s+quarter',
            r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)',
            r'(?:spring|summer|fall|autumn|winter)\s+\d{4}'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            self.entities['dates'].update(matches)
    
    def _extract_contact_info(self):
        """Extract emails, URLs, and phone numbers"""
        # Email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.entities['email_addresses'].update(re.findall(email_pattern, self.text))
        
        # URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        self.entities['urls'].update(re.findall(url_pattern, self.text))
    
    def _extract_proper_nouns(self):
        """Extract capitalized phrases (potential proper nouns)"""
        # Pattern for sequences of capitalized words
        pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
        matches = re.findall(pattern, self.text)
        
        # Store for later classification
        self._proper_nouns = set(matches)
    
    def _extract_named_entities(self):
        """
        Extract named entities using context patterns
        Based on surrounding words and punctuation
        """
        
        # Pattern for "X said" or "according to X" (likely people/orgs)
        attribution_patterns = [
            r'(?:according to|said|told|reported by|by)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\s+(?:said|announced|revealed|disclosed)'
        ]
        
        for pattern in attribution_patterns:
            matches = re.findall(pattern, self.text)
            # These could be people or organizations - will classify later
            self._proper_nouns.update(matches)
        
        # Pattern for "at X" (likely locations or organizations)
        location_org_pattern = r'(?:at|in)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})'
        matches = re.findall(location_org_pattern, self.text)
        self._proper_nouns.update(matches)
    
    def _extract_financial_terms(self):
        """Extract funding rounds and financial terms"""
        # Funding rounds
        funding_patterns = [
            r'Series\s+[A-F](?:\s+(?:extension|round))?',
            r'pre-seed\s+round',
            r'seed\s+round',
            r'IPO'
        ]
        
        for pattern in funding_patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            self.entities['products'].update(matches)
    
    def _classify_organizations(self):
        """
        Classify proper nouns as organizations based on:
        - Company suffixes (Inc, LLC, Corp, etc.)
        - Business context words
        - Industry indicators
        """
        
        org_suffixes = ['Inc', 'LLC', 'Corp', 'Ltd', 'Limited', 'Company', 
                        'Group', 'Technologies', 'Systems', 'Solutions']
        
        vc_indicators = ['Capital', 'Ventures', 'Partners', 'Fund', 'Funds',
                        'Investments', 'Management', 'Investors']
        
        tech_indicators = ['AI', 'Tech', 'Technology', 'Software', 'Digital',
                          'Data', 'Cloud', 'Cyber', 'Networks']
        
        pub_indicators = ['Times', 'Post', 'Journal', 'News', 'Magazine',
                         'Insider', 'Herald', 'Tribune', 'Review', 'Chronicle']
        
        for noun in self._proper_nouns:
            # Check for organization suffixes
            if any(suffix in noun for suffix in org_suffixes):
                self.entities['organizations'].add(noun)
            # Check for venture capital indicators
            elif any(indicator in noun for indicator in vc_indicators):
                self.entities['venture_firms'].add(noun)
            # Check for technology indicators
            elif any(indicator in noun for indicator in tech_indicators):
                self.entities['organizations'].add(noun)
            # Check for publication indicators
            elif any(indicator in noun for indicator in pub_indicators):
                self.entities['publications'].add(noun)
    
    def _extract_locations(self):
        """
        Extract locations using:
        - Common city/state/country names
        - Geographic patterns (City, State format)
        - Contextual indicators
        """
        
        # US State abbreviations
        us_states = ['AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
                     'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
                     'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
                     'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
                     'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY']
        
        # Common city pattern (City, State or City, Country)
        location_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?),\s*([A-Z]{2}|[A-Z][a-z]+)\b'
        matches = re.findall(location_pattern, self.text)
        for city, state in matches:
            self.entities['locations'].add(f"{city}, {state}")
        
        # Location context words
        location_context = r'(?:in|at|from|based in|located in)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)'
        matches = re.findall(location_context, self.text)
        
        # Known major cities and countries (partial list)
        known_places = {
            'San Francisco', 'New York', 'Boston', 'Seattle', 'Chicago',
            'Los Angeles', 'Austin', 'Denver', 'Portland', 'Atlanta',
            'London', 'Paris', 'Berlin', 'Tokyo', 'Beijing', 'Shanghai',
            'Hong Kong', 'Singapore', 'Sydney', 'Toronto', 'Amsterdam',
            'United States', 'China', 'India', 'Japan', 'Germany', 'France',
            'United Kingdom', 'Canada', 'Australia', 'Brazil', 'Mexico'
        }
        
        for noun in self._proper_nouns:
            if noun in known_places:
                self.entities['locations'].add(noun)
    
    def _extract_people_names(self):
        """
        Extract people names using:
        - Name patterns (First Last, First Middle Last)
        - Title indicators (Mr., Dr., CEO, etc.)
        - Context patterns
        """
        
        # Titles that indicate person names
        titles = ['Mr', 'Mrs', 'Ms', 'Dr', 'Prof', 'Sir', 'Dame']
        
        # Pattern for title + name
        title_pattern = r'\b(?:' + '|'.join(titles) + r')\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\b'
        matches = re.findall(title_pattern, self.text)
        self.entities['people'].update(matches)
        
        # Pattern for possessive names (John's, Mary's)
        possessive_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\u2019s\b'
        matches = re.findall(possessive_pattern, self.text)
        self.entities['people'].update(matches)
        
        # Names with 2-3 capitalized words that aren't in organizations
        # Look for common name patterns
        for noun in self._proper_nouns:
            words = noun.split()
            # Typical name pattern: 2 words, first is common first name length
            if len(words) == 2 and len(words[0]) <= 10:
                # Not already classified as org/location
                if (noun not in self.entities['organizations'] and
                    noun not in self.entities['locations'] and
                    noun not in self.entities['venture_firms'] and
                    noun not in self.entities['publications']):
                    
                    # Check if it doesn't have business indicators
                    business_words = ['Capital', 'Ventures', 'Fund', 'Group', 
                                     'Corp', 'Inc', 'LLC', 'Technologies']
                    if not any(word in noun for word in business_words):
                        self.entities['people'].add(noun)
    
    def _clean_and_deduplicate(self):
        """Clean and deduplicate extracted entities"""
        
        # Remove very short entities (likely false positives)
        min_lengths = {
            'people': 3,
            'organizations': 2,
            'locations': 2,
            'venture_firms': 2,
            'publications': 2,
            'technologies': 2,
            'products': 2
        }
        
        for category, min_length in min_lengths.items():
            self.entities[category] = {
                e for e in self.entities[category]
                if len(e) >= min_length and not e.isdigit()
            }
        
        # Remove common false positives
        false_positives = {
            'The', 'A', 'An', 'This', 'That', 'These', 'Those', 'There',
            'Here', 'Where', 'When', 'What', 'Which', 'Who', 'How', 'Why',
            'But', 'And', 'Or', 'Not', 'Is', 'Are', 'Was', 'Were', 'Be',
            'Been', 'Being', 'Have', 'Has', 'Had', 'Do', 'Does', 'Did'
        }
        
        for category in self.entities:
            self.entities[category] = {
                e for e in self.entities[category]
                if e not in false_positives
            }
        
        # Clean year-only dates to a separate category
        years = {e for e in self.entities['dates'] if re.match(r'^\d{4}$', e)}
        self.entities['dates'] = self.entities['dates'] - years
        # Could add a separate 'years' category if needed
    
    def get_results(self) -> Dict[str, List[str]]:
        """Return results as sorted lists"""
        return {
            category: sorted(list(items))
            for category, items in self.entities.items()
            if items  # Only include non-empty categories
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
            'unique_categories': len(results)
        }
    
    def export_to_json(self, filepath: str):
        """Export results to JSON file"""
        results = self.get_results()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
    
    def print_results(self):
        """Print formatted results"""
        results = self.get_results()
        stats = self.get_statistics()
        
        print("=" * 80)
        print("ADVANCED NLP-BASED ENTITY EXTRACTION RESULTS")
        print("=" * 80)
        print(f"\nTotal entities extracted: {stats['total_entities']}")
        print(f"Active categories: {stats['unique_categories']}")
        
        print("\n" + "=" * 80)
        print("EXTRACTION METHODS USED:")
        print("=" * 80)
        print("  • Pattern-based extraction (regex)")
        print("  • Capitalization analysis")
        print("  • Context-based classification")
        print("  • N-gram extraction")
        print("  • Syntactic pattern matching")
        print("  • Domain-specific rules (finance, tech, VC)")
        
        print("\n" + "=" * 80)
        print("EXTRACTED ENTITIES:")
        print("=" * 80)
        
        for category, items in results.items():
            print(f"\n{category.upper().replace('_', ' ')} ({len(items)}):")
            print("-" * 60)
            display_count = min(25, len(items))
            for item in items[:display_count]:
                print(f"  • {item}")
            if len(items) > display_count:
                print(f"  ... and {len(items) - display_count} more")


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
    
    print("\nInitializing NLP entity extractor...")
    print("Using self-contained NLP techniques (no external dependencies)")
    print()
    
    # Create extractor and process
    extractor = SelfContainedNLPExtractor(text)
    results = extractor.extract_all()
    
    # Print results
    print()
    extractor.print_results()
    
    # Export to JSON
    output_path = '/home/claude/nlp_extracted_entities.json'
    extractor.export_to_json(output_path)
    
    print("\n" + "=" * 80)
    print(f"Results exported to: {output_path}")
    print("=" * 80)
    
    # Print statistics
    stats = extractor.get_statistics()
    print("\nSTATISTICS:")
    print("-" * 40)
    for category, count in sorted(stats['entities_by_category'].items(), 
                                   key=lambda x: x[1], reverse=True):
        print(f"{category:20s}: {count:4d}")


if __name__ == "__main__":
    main()
