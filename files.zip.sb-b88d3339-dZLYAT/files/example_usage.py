#!/usr/bin/env python3
"""
Example script demonstrating how to use the MboxParser class
"""

from mbox_parser import MboxParser
from datetime import datetime


def example_basic_usage(mbox_file):
    """Basic usage example"""
    print("=" * 60)
    print("BASIC USAGE EXAMPLE")
    print("=" * 60)
    
    # Initialize parser
    parser = MboxParser(mbox_file)
    
    # Get message count
    count = parser.get_message_count()
    print(f"\nTotal messages in mailbox: {count}")
    
    # Get first 5 messages
    print("\nFirst 5 messages:")
    messages = parser.get_all_messages()
    for i, msg in enumerate(messages[:5]):
        print(f"\n  [{i+1}] {msg['subject']}")
        print(f"      From: {msg['from']}")
        print(f"      Date: {msg['date_str']}")


def example_search(mbox_file):
    """Search example"""
    print("\n" + "=" * 60)
    print("SEARCH EXAMPLE")
    print("=" * 60)
    
    parser = MboxParser(mbox_file)
    
    # Search for messages
    search_term = "meeting"
    print(f"\nSearching for '{search_term}' in subjects...")
    results = parser.search_messages(search_term, field='subject')
    
    print(f"Found {len(results)} matching messages:")
    for i, msg in enumerate(results[:5]):  # Show first 5
        print(f"\n  [{i+1}] {msg['subject']}")
        print(f"      From: {msg['from']}")


def example_statistics(mbox_file):
    """Statistics example"""
    print("\n" + "=" * 60)
    print("STATISTICS EXAMPLE")
    print("=" * 60)
    
    parser = MboxParser(mbox_file)
    stats = parser.get_statistics()
    
    print(f"\nTotal messages: {stats['total_messages']}")
    print(f"Unique senders: {stats['unique_senders']}")
    
    print("\nTop 5 senders:")
    for sender, count in stats['top_senders'][:5]:
        print(f"  {count:4d} messages - {sender}")
    
    print("\nMessages by year:")
    for year, count in stats['messages_by_year']:
        print(f"  {year}: {count} messages")


def example_detailed_message(mbox_file):
    """Example showing detailed message information"""
    print("\n" + "=" * 60)
    print("DETAILED MESSAGE EXAMPLE")
    print("=" * 60)
    
    parser = MboxParser(mbox_file)
    messages = parser.get_all_messages()
    
    if messages:
        msg = messages[0]  # Get first message
        print("\nFirst message details:")
        print(f"\nSubject: {msg['subject']}")
        print(f"From: {msg['from']}")
        print(f"To: {msg['to']}")
        print(f"Date: {msg['date_str']}")
        print(f"Message ID: {msg['message_id']}")
        print(f"\nBody preview (first 200 chars):")
        print(msg['body'][:200])
        if len(msg['body']) > 200:
            print("...")


def example_custom_processing(mbox_file):
    """Example of custom message processing"""
    print("\n" + "=" * 60)
    print("CUSTOM PROCESSING EXAMPLE")
    print("=" * 60)
    
    parser = MboxParser(mbox_file)
    
    # Count messages by sender domain
    domain_counts = {}
    messages = parser.get_all_messages()
    
    for msg in messages:
        from_addr = msg.get('from', '')
        if '@' in from_addr:
            # Extract domain
            domain = from_addr.split('@')[-1].split('>')[0].strip()
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
    
    print("\nMessages by sender domain:")
    sorted_domains = sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)
    for domain, count in sorted_domains[:10]:
        print(f"  {count:4d} - {domain}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python example_usage.py <mbox_file>")
        print("\nThis script demonstrates various ways to use the MboxParser")
        sys.exit(1)
    
    mbox_file = sys.argv[1]
    
    try:
        # Run all examples
        example_basic_usage(mbox_file)
        example_search(mbox_file)
        example_statistics(mbox_file)
        example_detailed_message(mbox_file)
        example_custom_processing(mbox_file)
        
        print("\n" + "=" * 60)
        print("All examples completed!")
        print("=" * 60)
        
    except FileNotFoundError:
        print(f"Error: MBOX file not found: {mbox_file}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
