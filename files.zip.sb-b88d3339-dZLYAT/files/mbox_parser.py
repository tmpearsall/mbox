#!/usr/bin/env python3
"""
MBOX File Parser
Parses mbox format email archives and extracts message information
"""

import mailbox
import email
from email.utils import parsedate_to_datetime
from datetime import datetime
import sys
import argparse
from pathlib import Path


class MboxParser:
    def __init__(self, mbox_path):
        """Initialize the parser with an mbox file path"""
        self.mbox_path = Path(mbox_path)
        if not self.mbox_path.exists():
            raise FileNotFoundError(f"MBOX file not found: {mbox_path}")
        
        self.mbox = mailbox.mbox(str(self.mbox_path))
    
    def get_message_count(self):
        """Return the total number of messages in the mbox file"""
        return len(self.mbox)
    
    def parse_message(self, message):
        """Extract key information from a single message"""
        try:
            # Extract basic headers
            subject = message.get('subject', 'No Subject')
            from_addr = message.get('from', 'Unknown')
            to_addr = message.get('to', 'Unknown')
            date_str = message.get('date', '')
            
            # Parse date
            try:
                date = parsedate_to_datetime(date_str) if date_str else None
            except:
                date = None
            
            # Extract body
            body = self.get_body(message)
            
            return {
                'subject': subject,
                'from': from_addr,
                'to': to_addr,
                'date': date,
                'date_str': date_str,
                'body': body,
                'message_id': message.get('message-id', 'Unknown')
            }
        except Exception as e:
            return {
                'error': str(e),
                'raw_message': str(message)[:200]
            }
    
    def get_body(self, message):
        """Extract the body text from a message"""
        body = ""
        
        if message.is_multipart():
            # Handle multipart messages
            for part in message.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                # Get text/plain parts
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    try:
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
                    except:
                        pass
        else:
            # Handle simple text messages
            try:
                body = message.get_payload(decode=True).decode('utf-8', errors='ignore')
            except:
                body = str(message.get_payload())
        
        return body.strip()
    
    def get_all_messages(self):
        """Parse and return all messages"""
        messages = []
        for key, message in self.mbox.items():
            parsed = self.parse_message(message)
            parsed['key'] = key
            messages.append(parsed)
        return messages
    
    def search_messages(self, search_term, field='subject'):
        """Search for messages containing a term in a specific field"""
        results = []
        search_term_lower = search_term.lower()
        
        for key, message in self.mbox.items():
            parsed = self.parse_message(message)
            
            if field == 'all':
                # Search in all fields
                search_text = f"{parsed.get('subject', '')} {parsed.get('from', '')} {parsed.get('to', '')} {parsed.get('body', '')}"
                if search_term_lower in search_text.lower():
                    parsed['key'] = key
                    results.append(parsed)
            else:
                # Search in specific field
                field_value = parsed.get(field, '')
                if search_term_lower in str(field_value).lower():
                    parsed['key'] = key
                    results.append(parsed)
        
        return results
    
    def get_messages_by_date_range(self, start_date=None, end_date=None):
        """Get messages within a date range"""
        results = []
        
        for key, message in self.mbox.items():
            parsed = self.parse_message(message)
            msg_date = parsed.get('date')
            
            if msg_date:
                include = True
                if start_date and msg_date < start_date:
                    include = False
                if end_date and msg_date > end_date:
                    include = False
                
                if include:
                    parsed['key'] = key
                    results.append(parsed)
        
        return results
    
    def get_statistics(self):
        """Get statistics about the mbox file"""
        total = self.get_message_count()
        senders = {}
        years = {}
        
        for message in self.mbox:
            # Count senders
            from_addr = message.get('from', 'Unknown')
            senders[from_addr] = senders.get(from_addr, 0) + 1
            
            # Count by year
            date_str = message.get('date', '')
            try:
                date = parsedate_to_datetime(date_str)
                year = date.year
                years[year] = years.get(year, 0) + 1
            except:
                pass
        
        return {
            'total_messages': total,
            'unique_senders': len(senders),
            'top_senders': sorted(senders.items(), key=lambda x: x[1], reverse=True)[:10],
            'messages_by_year': sorted(years.items())
        }
    
    def export_to_text(self, output_path, max_messages=None):
        """Export messages to a text file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            count = 0
            for key, message in self.mbox.items():
                if max_messages and count >= max_messages:
                    break
                
                parsed = self.parse_message(message)
                f.write("=" * 80 + "\n")
                f.write(f"From: {parsed['from']}\n")
                f.write(f"To: {parsed['to']}\n")
                f.write(f"Date: {parsed['date_str']}\n")
                f.write(f"Subject: {parsed['subject']}\n")
                f.write("-" * 80 + "\n")
                f.write(parsed['body'])
                f.write("\n\n")
                count += 1
        
        print(f"Exported {count} messages to {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Parse and analyze MBOX files')
    parser.add_argument('mbox_file', help='Path to the MBOX file')
    parser.add_argument('--stats', action='store_true', help='Show statistics')
    parser.add_argument('--list', action='store_true', help='List all messages')
    parser.add_argument('--search', help='Search for a term')
    parser.add_argument('--field', default='subject', help='Field to search in (subject, from, to, body, all)')
    parser.add_argument('--export', help='Export messages to text file')
    parser.add_argument('--max', type=int, help='Maximum number of messages to process')
    
    args = parser.parse_args()
    
    try:
        mbox_parser = MboxParser(args.mbox_file)
        
        if args.stats:
            print("\n=== MBOX Statistics ===")
            stats = mbox_parser.get_statistics()
            print(f"Total messages: {stats['total_messages']}")
            print(f"Unique senders: {stats['unique_senders']}")
            print("\nTop 10 senders:")
            for sender, count in stats['top_senders']:
                print(f"  {count:4d} - {sender}")
            print("\nMessages by year:")
            for year, count in stats['messages_by_year']:
                print(f"  {year}: {count}")
        
        elif args.list:
            print("\n=== Message List ===")
            messages = mbox_parser.get_all_messages()
            max_msgs = args.max if args.max else len(messages)
            for i, msg in enumerate(messages[:max_msgs]):
                print(f"\n[{i+1}] {msg.get('subject', 'No Subject')}")
                print(f"    From: {msg.get('from', 'Unknown')}")
                print(f"    Date: {msg.get('date_str', 'Unknown')}")
        
        elif args.search:
            print(f"\n=== Searching for '{args.search}' in '{args.field}' ===")
            results = mbox_parser.search_messages(args.search, args.field)
            print(f"Found {len(results)} matches")
            for i, msg in enumerate(results):
                print(f"\n[{i+1}] {msg.get('subject', 'No Subject')}")
                print(f"    From: {msg.get('from', 'Unknown')}")
                print(f"    Date: {msg.get('date_str', 'Unknown')}")
        
        elif args.export:
            mbox_parser.export_to_text(args.export, args.max)
        
        else:
            # Default: show basic info
            count = mbox_parser.get_message_count()
            print(f"\nMBOX file: {args.mbox_file}")
            print(f"Total messages: {count}")
            print("\nUse --help to see available options")
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
