# MBOX Parser

A Python program for parsing and analyzing MBOX format email archives.

## Features

- Parse MBOX files and extract email messages
- Search messages by subject, sender, recipient, or body
- Get statistics (message count, top senders, messages by year)
- Export messages to text files
- List all messages with details
- Filter messages by date range

## Requirements

- Python 3.6 or higher
- No external dependencies (uses Python standard library)

## Usage

### Basic Information
```bash
python mbox_parser.py your_mailbox.mbox
```

### Show Statistics
```bash
python mbox_parser.py your_mailbox.mbox --stats
```

### List All Messages
```bash
python mbox_parser.py your_mailbox.mbox --list
```

### List Limited Number of Messages
```bash
python mbox_parser.py your_mailbox.mbox --list --max 10
```

### Search Messages
```bash
# Search in subject (default)
python mbox_parser.py your_mailbox.mbox --search "meeting"

# Search in specific field
python mbox_parser.py your_mailbox.mbox --search "john@example.com" --field from

# Search in all fields
python mbox_parser.py your_mailbox.mbox --search "project" --field all
```

### Export to Text File
```bash
# Export all messages
python mbox_parser.py your_mailbox.mbox --export output.txt

# Export first 50 messages
python mbox_parser.py your_mailbox.mbox --export output.txt --max 50
```

## Using as a Library

You can also import and use the parser in your own Python scripts:

```python
from mbox_parser import MboxParser

# Initialize parser
parser = MboxParser('path/to/mailbox.mbox')

# Get message count
count = parser.get_message_count()
print(f"Total messages: {count}")

# Get all messages
messages = parser.get_all_messages()
for msg in messages:
    print(f"Subject: {msg['subject']}")
    print(f"From: {msg['from']}")
    print(f"Date: {msg['date']}")
    print(f"Body: {msg['body'][:100]}...")
    print()

# Search messages
results = parser.search_messages('important', field='subject')
print(f"Found {len(results)} matching messages")

# Get statistics
stats = parser.get_statistics()
print(f"Total: {stats['total_messages']}")
print(f"Unique senders: {stats['unique_senders']}")

# Export to file
parser.export_to_text('output.txt', max_messages=100)
```

## Output Format

### Statistics Output
- Total message count
- Number of unique senders
- Top 10 senders by message count
- Message distribution by year

### Message List Output
Each message shows:
- Subject
- From address
- Date

### Search Results
Shows matching messages with:
- Subject
- From address
- Date

### Exported Text
Each message includes:
- From, To, Date, Subject headers
- Full message body
- Separator lines between messages

## Notes

- The parser handles both plain text and multipart MIME messages
- Character encoding issues are handled gracefully
- Large MBOX files may take time to process
- Search is case-insensitive

## Common MBOX Sources

MBOX files can be exported from:
- Gmail (via Google Takeout)
- Thunderbird
- Apple Mail
- Most Unix mail systems
- Email archiving tools
