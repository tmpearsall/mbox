#!/usr/bin/env python3
"""
Enhanced Entity Relationship Application
Advanced relationship extraction with visualization capabilities
"""

import re
import json
from collections import defaultdict
from typing import Dict, List, Set, Tuple


class EnhancedRelationshipExtractor:
    """
    Advanced entity relationship extraction with improved pattern matching
    """
    
    def __init__(self, text: str):
        self.text = text
        self.sentences = self._split_sentences(text)
        self.entities = defaultdict(list)
        self.relationships = []
        
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        sentences = re.split(r'[.!?]+\s+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 10]
    
    def extract_all(self):
        """Extract all entities and relationships"""
        print("Phase 1: Extracting entities...")
        self._extract_all_entities()
        
        print("Phase 2: Extracting relationships...")
        self._extract_all_relationships()
        
        print(f"\n✓ Extracted {sum(len(v) for v in self.entities.values())} entities")
        print(f"✓ Extracted {len(self.relationships)} relationships")
    
    def _extract_all_entities(self):
        """Extract all entity types"""
        # Companies and startups
        company_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\s*,\s*a\s+(?:\w+-)?(?:year-old|old)\s+(\w+)\s+(?:startup|company)'
        for match in re.finditer(company_pattern, self.text):
            company = match.group(1)
            location = match.group(2)
            self.entities['companies'].append({
                'name': company,
                'type': 'company',
                'context': match.group(0)
            })
        
        # Money amounts
        money_pattern = r'\$\d+(?:,\d{3})*(?:\.\d+)?\s*(?:million|billion)?'
        for match in re.finditer(money_pattern, self.text, re.IGNORECASE):
            self.entities['money'].append({
                'amount': match.group(0),
                'type': 'money'
            })
        
        # Funding rounds
        funding_pattern = r'(Series\s+[A-F]|pre-seed|seed|IPO)(?:\s+(?:round|extension))?'
        for match in re.finditer(funding_pattern, self.text, re.IGNORECASE):
            self.entities['funding_rounds'].append({
                'round': match.group(0),
                'type': 'funding_round'
            })
        
        # Investors/VC firms
        investor_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Capital|Ventures|Partners|Fund|Investments|Management))'
        for match in re.finditer(investor_pattern, self.text):
            self.entities['investors'].append({
                'name': match.group(1),
                'type': 'investor'
            })
        
        # People
        people_pattern = r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)(?:\u2019s|,\s+(?:CEO|founder|president|chairman))'
        for match in re.finditer(people_pattern, self.text):
            self.entities['people'].append({
                'name': match.group(1),
                'type': 'person'
            })
        
        # Locations
        location_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?),\s*([A-Z]{2}|[A-Z][a-z]+)\b'
        for match in re.finditer(location_pattern, self.text):
            self.entities['locations'].append({
                'location': match.group(0),
                'type': 'location'
            })
        
        # Dates
        date_pattern = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}'
        for match in re.finditer(date_pattern, self.text):
            self.entities['dates'].append({
                'date': match.group(0),
                'type': 'date'
            })
    
    def _extract_all_relationships(self):
        """Extract all relationship types"""
        self._extract_funding_relationships()
        self._extract_investment_relationships()
        self._extract_location_relationships()
        self._extract_acquisition_relationships()
        self._extract_leadership_relationships()
        self._extract_valuation_relationships()
    
    def _extract_funding_relationships(self):
        """Company raised $X in Series Y"""
        pattern = r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\s+(?:raised|secured|closed)\s+(?:a\s+)?(\$[\d,]+(?:\.\d+)?\s*(?:million|billion)?)\s+(?:(?:Series\s+[A-F]|pre-seed|seed)\s+)?(?:round)?'
        
        for sentence in self.sentences:
            for match in re.finditer(pattern, sentence):
                company = match.group(1)
                amount = match.group(2)
                
                self.relationships.append({
                    'source': company,
                    'source_type': 'company',
                    'target': amount,
                    'target_type': 'money',
                    'relation': 'RAISED_FUNDING',
                    'context': sentence[:150]
                })
                
                # Extract funding round if present
                round_match = re.search(r'(Series\s+[A-F]|pre-seed|seed|IPO)', sentence, re.IGNORECASE)
                if round_match:
                    self.relationships.append({
                        'source': company,
                        'source_type': 'company',
                        'target': round_match.group(1),
                        'target_type': 'funding_round',
                        'relation': 'FUNDING_ROUND',
                        'context': sentence[:150]
                    })
    
    def _extract_investment_relationships(self):
        """Led by Investor / with participation from Investor"""
        # Led by pattern
        led_pattern = r'(?:led|co-led)\s+by\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:Capital|Ventures|Partners|Fund))?)'
        
        for sentence in self.sentences:
            # Find company in sentence
            company_match = re.search(r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})', sentence)
            if company_match:
                company = company_match.group(1)
                
                for match in re.finditer(led_pattern, sentence):
                    investor = match.group(1)
                    self.relationships.append({
                        'source': investor,
                        'source_type': 'investor',
                        'target': company,
                        'target_type': 'company',
                        'relation': 'LED_INVESTMENT_IN',
                        'context': sentence[:150]
                    })
        
        # Participation pattern
        part_pattern = r'with\s+(?:additional\s+)?participation\s+from\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:Capital|Ventures|Partners|Fund))?)'
        
        for sentence in self.sentences:
            company_match = re.search(r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})', sentence)
            if company_match:
                company = company_match.group(1)
                
                for match in re.finditer(part_pattern, sentence):
                    investor = match.group(1)
                    self.relationships.append({
                        'source': investor,
                        'source_type': 'investor',
                        'target': company,
                        'target_type': 'company',
                        'relation': 'INVESTED_IN',
                        'context': sentence[:150]
                    })
    
    def _extract_location_relationships(self):
        """Company based in Location"""
        patterns = [
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}),\s+a\s+.*?([A-Z][a-z]+(?:,\s*[A-Z]{2})?)\s+(?:startup|company)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\s+.*?based\s+(?:in|at)\s+([A-Z][a-z]+(?:,\s*[A-Z]{2})?)'
        ]
        
        for sentence in self.sentences:
            for pattern in patterns:
                for match in re.finditer(pattern, sentence):
                    company = match.group(1)
                    location = match.group(2)
                    
                    self.relationships.append({
                        'source': company,
                        'source_type': 'company',
                        'target': location,
                        'target_type': 'location',
                        'relation': 'LOCATED_IN',
                        'context': sentence[:150]
                    })
    
    def _extract_acquisition_relationships(self):
        """Company A acquired Company B"""
        patterns = [
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:has\s+)?(?:agreed\s+to\s+)?(?:acquire|acquired|is\s+acquiring)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+is\s+buying\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
        ]
        
        for sentence in self.sentences:
            for pattern in patterns:
                for match in re.finditer(pattern, sentence):
                    acquirer = match.group(1)
                    acquired = match.group(2)
                    
                    self.relationships.append({
                        'source': acquirer,
                        'source_type': 'company',
                        'target': acquired,
                        'target_type': 'company',
                        'relation': 'ACQUIRED',
                        'context': sentence[:150]
                    })
                    
                    # Extract deal value if present
                    value_match = re.search(r'(\$[\d,]+(?:\.\d+)?\s*(?:million|billion)?)', sentence)
                    if value_match:
                        self.relationships.append({
                            'source': acquirer,
                            'source_type': 'company',
                            'target': value_match.group(1),
                            'target_type': 'money',
                            'relation': 'ACQUISITION_VALUE',
                            'context': sentence[:150]
                        })
    
    def _extract_leadership_relationships(self):
        """Person leads/founded Company"""
        patterns = [
            r"([A-Z][a-z]+\s+[A-Z][a-z]+)\u2019s\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            r'([A-Z][a-z]+\s+[A-Z][a-z]+),\s+(?:CEO|founder|president|chairman)\s+(?:of\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
        ]
        
        for sentence in self.sentences:
            for pattern in patterns:
                for match in re.finditer(pattern, sentence):
                    person = match.group(1)
                    company = match.group(2)
                    
                    self.relationships.append({
                        'source': person,
                        'source_type': 'person',
                        'target': company,
                        'target_type': 'company',
                        'relation': 'LEADS',
                        'context': sentence[:150]
                    })
    
    def _extract_valuation_relationships(self):
        """Company valued at $X"""
        pattern = r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\s+.*?at\s+a\s+(\$[\d,]+(?:\.\d+)?\s*(?:million|billion)?)\s+valuation'
        
        for sentence in self.sentences:
            for match in re.finditer(pattern, sentence):
                company = match.group(1)
                valuation = match.group(2)
                
                self.relationships.append({
                    'source': company,
                    'source_type': 'company',
                    'target': valuation,
                    'target_type': 'money',
                    'relation': 'VALUED_AT',
                    'context': sentence[:150]
                })
    
    def generate_html_visualization(self, output_path: str):
        """Generate an interactive HTML visualization"""
        html_template = """<!DOCTYPE html>
<html>
<head>
    <title>Entity Relationship Visualization</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        
        #graph {{
            width: 100%;
            height: 800px;
            background: white;
            border: 1px solid #ddd;
            border-radius: 8px;
        }}
        
        .node {{
            cursor: pointer;
        }}
        
        .node circle {{
            stroke: #fff;
            stroke-width: 2px;
        }}
        
        .node text {{
            font-size: 12px;
            pointer-events: none;
        }}
        
        .link {{
            stroke: #999;
            stroke-opacity: 0.6;
            stroke-width: 2px;
        }}
        
        .link-label {{
            font-size: 10px;
            fill: #666;
        }}
        
        #info {{
            margin-top: 20px;
            padding: 15px;
            background: white;
            border-radius: 8px;
            border: 1px solid #ddd;
        }}
        
        h1 {{
            margin: 0 0 20px 0;
        }}
        
        .legend {{
            padding: 15px;
            background: white;
            border-radius: 8px;
            border: 1px solid #ddd;
            margin-bottom: 20px;
        }}
        
        .legend-item {{
            display: inline-block;
            margin-right: 20px;
        }}
        
        .legend-color {{
            display: inline-block;
            width: 15px;
            height: 15px;
            margin-right: 5px;
            vertical-align: middle;
        }}
    </style>
</head>
<body>
    <h1>Entity Relationship Knowledge Graph</h1>
    
    <div class="legend">
        <div class="legend-item"><span class="legend-color" style="background: #ff6b6b;"></span>Companies</div>
        <div class="legend-item"><span class="legend-color" style="background: #4ecdc4;"></span>People</div>
        <div class="legend-item"><span class="legend-color" style="background: #95e1d3;"></span>Investors</div>
        <div class="legend-item"><span class="legend-color" style="background: #f38181;"></span>Money</div>
        <div class="legend-item"><span class="legend-color" style="background: #aa96da;"></span>Locations</div>
        <div class="legend-item"><span class="legend-color" style="background: #fcbad3;"></span>Funding Rounds</div>
    </div>
    
    <div id="graph"></div>
    <div id="info">Click on nodes to see details</div>
    
    <script>
        const data = {data};
        
        const width = document.getElementById('graph').clientWidth;
        const height = 800;
        
        const colorMap = {{
            'company': '#ff6b6b',
            'person': '#4ecdc4',
            'investor': '#95e1d3',
            'money': '#f38181',
            'location': '#aa96da',
            'funding_round': '#fcbad3'
        }};
        
        const svg = d3.select('#graph')
            .append('svg')
            .attr('width', width)
            .attr('height', height);
        
        const g = svg.append('g');
        
        // Add zoom
        const zoom = d3.zoom()
            .scaleExtent([0.1, 4])
            .on('zoom', (event) => {{
                g.attr('transform', event.transform);
            }});
        
        svg.call(zoom);
        
        const simulation = d3.forceSimulation(data.nodes)
            .force('link', d3.forceLink(data.links).id(d => d.id).distance(150))
            .force('charge', d3.forceManyBody().strength(-300))
            .force('center', d3.forceCenter(width / 2, height / 2))
            .force('collision', d3.forceCollide().radius(50));
        
        const link = g.append('g')
            .selectAll('line')
            .data(data.links)
            .enter()
            .append('line')
            .attr('class', 'link');
        
        const linkLabel = g.append('g')
            .selectAll('text')
            .data(data.links)
            .enter()
            .append('text')
            .attr('class', 'link-label')
            .text(d => d.relation);
        
        const node = g.append('g')
            .selectAll('g')
            .data(data.nodes)
            .enter()
            .append('g')
            .attr('class', 'node')
            .call(d3.drag()
                .on('start', dragstarted)
                .on('drag', dragged)
                .on('end', dragended))
            .on('click', showDetails);
        
        node.append('circle')
            .attr('r', d => d.type === 'company' ? 12 : 8)
            .attr('fill', d => colorMap[d.type] || '#999');
        
        node.append('text')
            .attr('dx', 15)
            .attr('dy', 4)
            .text(d => d.label.length > 20 ? d.label.substring(0, 20) + '...' : d.label);
        
        simulation.on('tick', () => {{
            link
                .attr('x1', d => d.source.x)
                .attr('y1', d => d.source.y)
                .attr('x2', d => d.target.x)
                .attr('y2', d => d.target.y);
            
            linkLabel
                .attr('x', d => (d.source.x + d.target.x) / 2)
                .attr('y', d => (d.source.y + d.target.y) / 2);
            
            node.attr('transform', d => `translate(${{d.x}},${{d.y}})`);
        }});
        
        function dragstarted(event, d) {{
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
        }}
        
        function dragged(event, d) {{
            d.fx = event.x;
            d.fy = event.y;
        }}
        
        function dragended(event, d) {{
            if (!event.active) simulation.alphaTarget(0);
            d.fx = null;
            d.fy = null;
        }}
        
        function showDetails(event, d) {{
            const connections = data.links.filter(l => l.source.id === d.id || l.target.id === d.id);
            let html = `<h3>${{d.label}} (${{d.type}})</h3>`;
            html += `<p><strong>Connections (${{connections.length}}):</strong></p><ul>`;
            connections.forEach(l => {{
                if (l.source.id === d.id) {{
                    html += `<li>${{l.relation}} → ${{l.target.label}}</li>`;
                }} else {{
                    html += `<li>${{l.source.label}} → ${{l.relation}}</li>`;
                }}
            }});
            html += '</ul>';
            document.getElementById('info').innerHTML = html;
        }}
    </script>
</body>
</html>"""
        
        # Build graph data
        nodes = []
        node_map = {}
        node_id = 0
        
        # Add all entities as nodes
        for entity_type, entities in self.entities.items():
            for entity in entities:
                label = entity.get('name') or entity.get('amount') or entity.get('location') or entity.get('date') or entity.get('round')
                if label and label not in node_map:
                    node_map[label] = node_id
                    nodes.append({
                        'id': node_id,
                        'label': label,
                        'type': entity_type.rstrip('s')
                    })
                    node_id += 1
        
        # Add relationships as links
        links = []
        for rel in self.relationships:
            source_id = node_map.get(rel['source'])
            target_id = node_map.get(rel['target'])
            
            if source_id is not None and target_id is not None:
                links.append({
                    'source': source_id,
                    'target': target_id,
                    'relation': rel['relation']
                })
        
        graph_data = {
            'nodes': nodes,
            'links': links
        }
        
        html = html_template.format(data=json.dumps(graph_data))
        
        with open(output_path, 'w') as f:
            f.write(html)
        
        print(f"✓ Interactive visualization saved to {output_path}")
    
    def generate_report(self) -> str:
        """Generate detailed report"""
        report = []
        report.append("=" * 80)
        report.append("ENTITY RELATIONSHIP ANALYSIS REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Summary
        report.append("SUMMARY:")
        report.append("-" * 60)
        report.append(f"Total Entities: {sum(len(v) for v in self.entities.values())}")
        report.append(f"Total Relationships: {len(self.relationships)}")
        report.append("")
        
        # Entity breakdown
        report.append("ENTITIES BY TYPE:")
        report.append("-" * 60)
        for entity_type, entities in sorted(self.entities.items()):
            report.append(f"  {entity_type.upper():20s}: {len(entities):3d}")
        report.append("")
        
        # Relationship breakdown
        report.append("RELATIONSHIPS BY TYPE:")
        report.append("-" * 60)
        rel_counts = defaultdict(int)
        for rel in self.relationships:
            rel_counts[rel['relation']] += 1
        
        for rel_type, count in sorted(rel_counts.items(), key=lambda x: x[1], reverse=True):
            report.append(f"  {rel_type:25s}: {count:3d}")
        report.append("")
        
        # Sample relationships
        report.append("SAMPLE RELATIONSHIPS:")
        report.append("-" * 60)
        
        by_type = defaultdict(list)
        for rel in self.relationships:
            by_type[rel['relation']].append(rel)
        
        for rel_type, rels in sorted(by_type.items()):
            report.append(f"\n{rel_type}:")
            for rel in rels[:5]:
                report.append(f"  • {rel['source']} → {rel['target']}")
        
        return "\n".join(report)
    
    def export_json(self, output_path: str):
        """Export all data as JSON"""
        data = {
            'entities': {k: v for k, v in self.entities.items()},
            'relationships': self.relationships,
            'summary': {
                'total_entities': sum(len(v) for v in self.entities.values()),
                'total_relationships': len(self.relationships)
            }
        }
        
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"✓ Data exported to {output_path}")


def main():
    """Main execution"""
    print("Reading document...")
    
    with open('/mnt/user-data/uploads/Elon_Musk_s_Lawsuit_Against_OpenAI_Is_Going_to_Trial.rtf', 'rb') as f:
        content = f.read().decode('utf-8', errors='ignore')
    
    # Convert RTF to text
    text = re.sub(r'\{[^}]*\}', '', content)
    text = re.sub(r'\\[a-z]+\d*\s?', ' ', text)
    text = re.sub(r'[{}\\]', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    print("\n" + "=" * 80)
    print("ENHANCED ENTITY RELATIONSHIP EXTRACTION")
    print("=" * 80)
    print()
    
    # Create extractor
    extractor = EnhancedRelationshipExtractor(text)
    
    # Extract
    extractor.extract_all()
    
    # Generate report
    print("\n" + extractor.generate_report())
    
    # Export
    extractor.export_json('/home/claude/relationships.json')
    extractor.generate_html_visualization('/home/claude/relationship_graph.html')
    
    print("\n" + "=" * 80)
    print("OUTPUTS:")
    print("=" * 80)
    print("  • relationships.json - Complete data export")
    print("  • relationship_graph.html - Interactive visualization")
    print("\nOpen relationship_graph.html in a browser to explore the knowledge graph!")


if __name__ == "__main__":
    main()
