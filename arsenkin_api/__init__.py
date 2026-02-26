"""
Arsenkin.ru API Integration Library

A Python client for the Arsenkin.ru SERP analysis API.

Example:
    >>> from arsenkin_api import ArsenkinClient, SearchEngine
    >>>
    >>> async def main():
    ...     async with ArsenkinClient(api_key="your-key") as client:
    ...         result = await client.submit_and_wait(
    ...             queries=["python tutorial"],
    ...             search_engine=SearchEngine.YANDEX_DESKTOP,
    ...             region="moscow"
    ...         )
    ...         print(f"Found {len(result.queries[0].results)} results")

For more examples, see the README.md file.
"""

__version__ = "0.1.0"
__author__ = "SEO Claw"
__email__ = "seo@arsenkin.ru"

from .client import (
    ArsenkinClient,
    ArsenkinAPIError,
    ArsenkinAuthError,
    ArsenkinTaskError,
    ArsenkinTimeoutError
)

from .models import (
    SearchEngine,
    TaskStatus,
    SearchResult,
    QueryResult,
    TaskResponse,
    TaskStatusResponse,
    TaskResult
)

from .export import (
    results_to_dataframe,
    results_to_clean_dataframe,
    export_to_csv,
    export_to_excel,
    analyze_results,
    merge_results
)

__all__ = [
    # Version
    "__version__",
    
    # Client
    "ArsenkinClient",
    "ArsenkinAPIError",
    "ArsenkinAuthError",
    "ArsenkinTaskError",
    "ArsenkinTimeoutError",
    
    # Models
    "SearchEngine",
    "TaskStatus",
    "SearchResult",
    "QueryResult",
    "TaskResponse",
    "TaskStatusResponse",
    "TaskResult",
    
    # Export
    "results_to_dataframe",
    "results_to_clean_dataframe",
    "export_to_csv",
    "export_to_excel",
    "analyze_results",
    "merge_results"
]
