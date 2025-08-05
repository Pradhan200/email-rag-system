# Email Semantic Search System

A powerful semantic search system for email corpora using sentence transformers and FAISS for efficient similarity search.

## Features

- **Semantic Search**: Find emails based on meaning, not just keywords
- **Fast Retrieval**: Uses FAISS for efficient vector similarity search
- **Flexible Filtering**: Filter by date range, sender, or similarity threshold
- **Interactive Mode**: Command-line interface for interactive searching
- **Rich Results**: Returns email metadata, similarity scores, and previews

## Prerequisites

Make sure you have the following data files in the `data/` directory:
- `email_index.faiss` - FAISS vector index
- `email_mapping.pkl` - Email ID mapping
- `emails_embedded_metadata.json` - Email metadata

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure your data files are in the correct location:
```
data/
├── email_index.faiss
├── email_mapping.pkl
└── emails_embedded_metadata.json
```

## Usage

### Command Line Interface

#### Basic Search
```bash
python search_emails.py "meeting schedule"
```

#### Search with Options
```bash
python search_emails.py "project deadline" --top-k 20 --threshold 0.3
```

#### Search with Filters
```bash
# Filter by sender
python search_emails.py "budget" --sender "john.doe@company.com"

# Filter by date range
python search_emails.py "meeting" --start-date "2001-01-01" --end-date "2001-12-31"

# Combined filters
python search_emails.py "report" --sender "enron" --start-date "2001-06-01" --end-date "2001-08-31"
```

#### Interactive Mode
```bash
python search_emails.py --interactive
```

### Programmatic Usage

```python
from search_emails import EmailSemanticSearch

# Initialize search system
search_system = EmailSemanticSearch()

# Basic search
results = search_system.search("quarterly report", top_k=10, threshold=0.2)

# Search with date filtering
results = search_system.search_by_date_range(
    query="meeting",
    start_date="2001-01-01",
    end_date="2001-12-31",
    top_k=5
)

# Search with sender filtering
results = search_system.search_by_sender(
    query="project",
    sender="enron",
    top_k=5
)

# Get specific email by ID
email = search_system.get_email_by_id("email_message_id")
```

## Example Queries

### Business Context
- "quarterly financial report"
- "budget approval process"
- "client presentation materials"
- "contract negotiation terms"
- "employee performance review"

### Technical Context
- "system maintenance schedule"
- "database migration plan"
- "security protocol update"
- "software deployment timeline"
- "network infrastructure changes"

### Project Management
- "project deadline extension"
- "team collaboration meeting"
- "resource allocation plan"
- "risk assessment report"
- "stakeholder communication"

## Output Format

Search results include:
- **Rank**: Result position
- **Similarity Score**: Semantic similarity (0-1)
- **Subject**: Email subject line
- **Sender**: Email sender address
- **Date**: Email date
- **Preview**: First 200 characters of email body
- **Email ID**: Unique email identifier
- **Search Time**: Query execution time in milliseconds

## Advanced Features

### Similarity Thresholds
Control result quality by setting minimum similarity scores:
- `0.0`: Include all results (default)
- `0.3`: Only high-quality matches
- `0.7`: Very strict matching

### Date Filtering
Filter emails by date ranges:
- Use ISO format: `YYYY-MM-DD`
- Supports partial dates
- Handles various date formats

### Sender Filtering
Filter by sender email addresses:
- Case-insensitive matching
- Partial matching supported
- Multiple sender patterns

## Performance Tips

1. **Use Appropriate Thresholds**: Higher thresholds (0.3+) for precise results
2. **Limit Result Count**: Use `--top-k` to control result size
3. **Combine Filters**: Use date/sender filters to narrow search scope
4. **Batch Processing**: For multiple queries, reuse the search system instance

## Troubleshooting

### Common Issues

1. **File Not Found Errors**
   - Ensure data files exist in `data/` directory
   - Check file permissions

2. **Memory Issues**
   - Reduce `top_k` parameter
   - Use higher similarity thresholds
   - Process in smaller batches

3. **Slow Performance**
   - Use filters to reduce search space
   - Increase similarity threshold
   - Consider using smaller FAISS index

### Error Messages

- `FAISS index not found`: Run the embedding pipeline first
- `Model loading failed`: Check sentence-transformers installation
- `Memory error`: Reduce batch size or use smaller index

## API Reference

### EmailSemanticSearch Class

#### Methods

- `search(query, top_k=10, threshold=0.0)`: Basic semantic search
- `search_by_date_range(query, start_date=None, end_date=None, top_k=10, threshold=0.0)`: Date-filtered search
- `search_by_sender(query, sender=None, top_k=10, threshold=0.0)`: Sender-filtered search
- `get_email_by_id(email_id)`: Retrieve specific email by ID

#### Parameters

- `query` (str): Search query text
- `top_k` (int): Number of results to return
- `threshold` (float): Minimum similarity score (0-1)
- `start_date` (str): Start date in YYYY-MM-DD format
- `end_date` (str): End date in YYYY-MM-DD format
- `sender` (str): Sender email address filter

## Examples

Run the example script to see various usage patterns:
```bash
python example_search.py
```

This will demonstrate:
- Basic semantic search
- Filtered searches
- Advanced query examples
- Interactive demo mode

## Contributing

To extend the search system:

1. Add new filter methods to `EmailSemanticSearch` class
2. Implement custom similarity metrics
3. Add support for additional metadata fields
4. Create new output formats

## License

This project is for educational and research purposes. 