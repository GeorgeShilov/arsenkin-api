# Arsenkin API - Python Client

A Python library for integrating with the [Arsenkin.ru](https://arsenkin.ru) SERP analysis API.

## Features

- ✅ Full API support for Yandex (XML, Desktop, Mobile), Google (Desktop, Mobile), and YouTube
- ✅ Async/await support with httpx
- ✅ Automatic task polling with configurable timeout
- ✅ Pandas DataFrame export for easy data analysis
- ✅ Clean handling of snippets, aggregators, and duplicate URLs/hosts
- ✅ Comprehensive error handling and logging
- ✅ Type hints for better IDE support

## Installation

### Basic Installation

```bash
pip install arsenkin-api
```

### With Pandas Support (recommended)

```bash
pip install "arsenkin-api[pandas]"
```

### With Excel Export Support

```bash
pip install "arsenkin-api[excel]"
```

### Development Installation

```bash
git clone https://github.com/seoclaw/arsenkin-api.git
cd arsenkin-api
pip install -e ".[all]"
```

## Quick Start

### New Simplified Interface (Recommended)

```python
import asyncio
from arsenkin_api import ArsenkinClient

async def main():
    # Initialize client with your API key
    async with ArsenkinClient(api_key="your-api-key") as client:
        # Use the new get_checktop method for SERP analysis
        result = await client.get_checktop(
            queries=["python tutorial", "django rest framework"],
            search_engines=[{"type": 1, "region": 213}],  # Yandex Moscow
            depth=10,
            is_snippet=True
        )
        
        # Access results
        for query_result in result.queries:
            print(f"\nQuery: {query_result.query}")
            for item in query_result.results[:5]:
                print(f"  {item.position}. {item.title}")
                print(f"     {item.url}")

asyncio.run(main())
```

### Legacy Interface

```python
import asyncio
from arsenkin_api import ArsenkinClient, SearchEngine

async def main():
    async with ArsenkinClient(api_key="your-api-key") as client:
        result = await client.submit_and_wait(
            queries=["python tutorial", "django rest framework"],
            search_engine=SearchEngine.YANDEX_DESKTOP,
            region="moscow"
        )
        
        for query_result in result.queries:
            print(f"\nQuery: {query_result.query}")
            for item in query_result.results[:5]:
                print(f"  {item.position}. {item.title}")
                print(f"     {item.url}")

asyncio.run(main())
```

## Usage Examples

### New get_checktop() Method (Recommended)

The `get_checktop()` method provides a simpler, more direct interface to the Arsenkin API:

```python
from arsenkin_api import ArsenkinClient

async def checktop_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        # Basic usage - analyze 10 queries on Yandex Moscow
        result = await client.get_checktop(
            queries=["seo tools", "keyword research", "backlink checker"],
            search_engines=[{"type": 1, "region": 213}]  # Yandex Moscow
        )
        
        print(f"Analyzed {len(result.queries)} queries")
        
        # Access detailed results
        for query_result in result.queries:
            print(f"\n{query_result.query}:")
            for item in query_result.results[:3]:
                print(f"  #{item.position}: {item.url}")
```

### Multiple Search Engines

```python
from arsenkin_api import ArsenkinClient

async def multi_engine_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        # Analyze across multiple search engines and regions
        result = await client.get_checktop(
            queries=["python courses"],
            search_engines=[
                {"type": 1, "region": 213},  # Yandex Moscow
                {"type": 1, "region": 2},    # Yandex St. Petersburg
                {"type": 2, "region": 213}   # Google Moscow
            ],
            depth=20
        )
        
        for query_result in result.queries:
            print(f"Engine: {query_result.search_engine}, Region: {query_result.region}")
            print(f"Total results: {len(query_result.results)}")
```

### With Snippets and Advanced Options

```python
from arsenkin_api import ArsenkinClient

async def advanced_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        # Get results with snippets
        result = await client.get_checktop(
            queries=["best restaurants moscow"],
            search_engines=[{"type": 1, "region": 213}],
            depth=10,
            is_snippet=True,      # Include snippets
            noreask=False         # Allow re-asking if needed
        )
        
        for query_result in result.queries:
            for item in query_result.results:
                print(f"{item.position}. {item.title}")
                print(f"   {item.snippet[:100]}...")
```

### Async Task Submission (Non-blocking)

```python
from arsenkin_api import ArsenkinClient

async def async_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        # Submit without waiting - get task_id immediately
        task_id = await client.get_checktop(
            queries=["long tail keywords"],
            search_engines=[{"type": 1, "region": 213}],
            wait=False  # Don't wait for completion
        )
        
        print(f"Task submitted: {task_id}")
        
        # ... do other work ...
        
        # Check status later
        status = await client.check_status(task_id)
        print(f"Status: {status.status}")
        
        # Get results when ready
        if status.status.value == "completed":
            result = await client.get_result(task_id)
```

### Legacy submit_and_wait() Method

For backward compatibility, the legacy methods still work:

```python
from arsenkin_api import ArsenkinClient, SearchEngine

async def basic_example():
    client = ArsenkinClient(api_key="your-api-key")
    
    try:
        # Submit task
        task_id = await client.submit_task(
            queries=["seo tools"],
            search_engine=SearchEngine.YANDEX_XML,
            region="moscow",
            depth=100
        )
        
        # Wait for completion
        result = await client.wait_for_result(task_id, timeout=300)
        
        # Process results
        print(f"Found {len(result.queries[0].results)} results")
        
    finally:
        await client.close()
```

### Using Context Manager (recommended)

```python
from arsenkin_api import ArsenkinClient, SearchEngine

async def context_manager_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        result = await client.submit_and_wait(
            queries=["buy laptop"],
            search_engine=SearchEngine.GOOGLE_DESKTOP,
            region="spb"
        )
        print(f"Task completed: {result.task_id}")
```

### Export to Pandas DataFrame

```python
from arsenkin_api import ArsenkinClient, SearchEngine, results_to_dataframe

async def pandas_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        # Get result and convert to DataFrame
        result = await client.submit_and_wait(
            queries=["python courses"],
            search_engine=SearchEngine.YANDEX_MOBILE,
            region="moscow"
        )
        
        df = results_to_dataframe(result)
        
        # Now you can use pandas operations
        print(df.head())
        print(f"Average position: {df['position'].mean()}")
        
        # Filter by position
        top_10 = df[df['position'] <= 10]
        
        # Export to CSV
        df.to_csv("results.csv", index=False)
```

### Export to CSV/Excel

```python
from arsenkin_api import ArsenkinClient, SearchEngine, export_to_csv, export_to_excel

async def export_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        result = await client.submit_and_wait(
            queries=["best restaurants"],
            search_engine=SearchEngine.YOUTUBE,
            depth=50
        )
        
        # Export to CSV
        export_to_csv(result, "youtube_results.csv")
        
        # Export to Excel (requires openpyxl)
        export_to_excel(result, "youtube_results.xlsx", sheet_name="YouTube")
```

### Analyze Results

```python
from arsenkin_api import ArsenkinClient, SearchEngine, analyze_results

async def analysis_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        result = await client.submit_and_wait(
            queries=["seo tips", "link building"],
            search_engine=SearchEngine.YANDEX_DESKTOP
        )
        
        stats = analyze_results(result)
        
        print(f"Total results: {stats['total_results']}")
        print(f"Unique domains: {stats['unique_domains']}")
        print(f"Aggregators found: {stats['aggregator_count']}")
        print(f"Repeat URLs: {stats['repeat_url_count']}")
```

### Batch Processing Multiple Queries

```python
from arsenkin_api import ArsenkinClient, SearchEngine, merge_results

async def batch_example():
    queries = [
        "python tutorial",
        "django tutorial",
        "fastapi tutorial",
        "flask tutorial"
    ]
    
    async with ArsenkinClient(api_key="your-api-key") as client:
        results = []
        
        for query in queries:
            print(f"Processing: {query}")
            result = await client.submit_and_wait(
                queries=[query],
                search_engine=SearchEngine.YANDEX_DESKTOP,
                region="moscow",
                timeout=300
            )
            results.append(result)
        
        # Merge all results
        combined_df = merge_results(results)
        combined_df.to_csv("batch_results.csv", index=False)
        print(f"Exported {len(combined_df)} total results")
```

### Custom Polling Configuration

```python
from arsenkin_api import ArsenkinClient, SearchEngine

async def custom_polling_example():
    # Custom timeout and poll interval
    client = ArsenkinClient(
        api_key="your-api-key",
        timeout=600,  # 10 minutes
        poll_interval=10  # Check every 10 seconds
    )
    
    try:
        result = await client.submit_and_wait(
            queries=["competitive analysis"],
            search_engine=SearchEngine.GOOGLE_MOBILE
        )
    finally:
        await client.close()
```

### Error Handling

```python
from arsenkin_api import (
    ArsenkinClient,
    SearchEngine,
    ArsenkinAPIError,
    ArsenkinAuthError,
    ArsenkinTaskError,
    ArsenkinTimeoutError
)

async def error_handling_example():
    async with ArsenkinClient(api_key="your-api-key") as client:
        try:
            result = await client.submit_and_wait(
                queries=["test query"],
                search_engine=SearchEngine.YANDEX_DESKTOP
            )
        except ArsenkinAuthError as e:
            print(f"Authentication failed: {e}")
        except ArsenkinTaskError as e:
            print(f"Task failed: {e}")
        except ArsenkinTimeoutError as e:
            print(f"Task timed out: {e}")
        except ArsenkinAPIError as e:
            print(f"API error: {e}")
```

## Supported Search Engines

```python
from arsenkin_api import SearchEngine

# All supported engines:
SearchEngine.YANDEX_XML      # Yandex XML API
SearchEngine.YANDEX_DESKTOP  # Yandex Desktop SERP
SearchEngine.YANDEX_MOBILE   # Yandex Mobile SERP
SearchEngine.GOOGLE_DESKTOP  # Google Desktop SERP
SearchEngine.GOOGLE_MOBILE   # Google Mobile SERP
SearchEngine.YOUTUBE         # YouTube Search
```

## API Reference

### ArsenkinClient

#### Constructor

```python
ArsenkinClient(
    api_key: str,           # Your Arsenkin.ru API key
    timeout: int = 300,     # Default timeout in seconds
    poll_interval: int = 5  # Status check interval in seconds
)
```

#### Primary Method (Recommended)

- `get_checktop(queries, search_engines, depth=10, is_snippet=False, noreask=False, wait=True, timeout=None, **kwargs)` → `TaskResult | str`
  - Execute the check-top tool for SERP analysis
  - **queries**: List of search queries to analyze
  - **search_engines**: List of engine configs `[{"type": 1, "region": 213}, ...]`
    - `type`: Search engine type (1=Yandex, 2=Google, etc.)
    - `region`: Numeric region code (213=Moscow, 2=St. Petersburg, etc.)
  - **depth**: Number of positions to analyze (default: 10)
  - **is_snippet**: Include snippets in results (default: False)
  - **noreask**: Disable re-asking (default: False)
  - **wait**: Wait for completion (default: True). If False, returns task_id
  - **timeout**: Maximum wait time in seconds (only if wait=True)
  - Returns `TaskResult` if wait=True, or `str` (task_id) if wait=False

#### Legacy Methods (Backward Compatible)

- `submit_task(queries, search_engine, region=None, depth=100, **kwargs)` → `str`
  - Submit a new task, returns task_id
  
- `check_status(task_id)` → `TaskStatusResponse`
  - Check task status
  
- `get_result(task_id)` → `TaskResult`
  - Get complete task results
  
- `wait_for_result(task_id, timeout=None, poll_interval=None)` → `TaskResult`
  - Wait for task completion
  
- `submit_and_wait(queries, search_engine, region=None, timeout=None, **kwargs)` → `TaskResult`
  - Submit and wait (convenience method)
  
- `get_results_dataframe(task_id)` → `pd.DataFrame`
  - Get results as DataFrame
  
- `submit_and_get_dataframe(queries, search_engine, region=None, timeout=None, **kwargs)` → `pd.DataFrame`
  - Submit, wait, and return DataFrame

### Data Models

#### SearchResult
- `position`: int - Position in SERP
- `url`: str - Result URL
- `title`: str - Result title
- `snippet`: str - Result snippet/description
- `domain`: str - Extracted domain
- `is_aggregator`: bool - Is aggregator result
- `is_repeat_url`: bool - Is duplicate URL
- `is_repeat_host`: bool - Is duplicate host

#### QueryResult
- `query`: str - Search query
- `search_engine`: str - Search engine used
- `region`: str - Search region
- `results`: List[SearchResult] - Search results
- `total_results`: int - Total results count

#### TaskResult
- `task_id`: str - Task identifier
- `status`: TaskStatus - Task status
- `queries`: List[QueryResult] - Query results
- `created_at`: str - Creation timestamp
- `completed_at`: str - Completion timestamp

## DataFrame Export

The `results_to_dataframe()` function returns a DataFrame with these columns:

| Column | Type | Description |
|--------|------|-------------|
| query | str | Search query |
| search_engine | str | Search engine used |
| region | str | Search region |
| position | int | Position in SERP |
| url | str | Result URL |
| title | str | Result title |
| snippet | str | Result snippet |

The `results_to_clean_dataframe()` function adds additional columns:

| Column | Type | Description |
|--------|------|-------------|
| domain | str | Extracted domain |
| is_aggregator | bool | Is aggregator result |
| is_repeat_url | bool | Is duplicate URL |
| is_repeat_host | bool | Is duplicate host |

## Logging

The library uses Python's standard logging module. To enable debug logging:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logging.getLogger("arsenkin_api").setLevel(logging.DEBUG)
```

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Code Formatting

```bash
black arsenkin_api/
ruff check arsenkin_api/
```

### Type Checking

```bash
mypy arsenkin_api/
```

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Support

For issues and questions:
- GitHub Issues: https://github.com/seoclaw/arsenkin-api/issues
- Documentation: https://arsenkin.ru/api/docs
