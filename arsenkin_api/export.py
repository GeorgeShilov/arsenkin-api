"""
Pandas export functions for Arsenkin.ru API results.
"""

from typing import List, Dict, Any, Optional, TYPE_CHECKING
import logging

if TYPE_CHECKING:
    import pandas as pd

from .models import TaskResult, QueryResult, SearchResult

logger = logging.getLogger(__name__)


def results_to_dataframe(result: TaskResult) -> 'pd.DataFrame':
    """
    Convert TaskResult to a pandas DataFrame.
    
    Args:
        result: TaskResult object from API
        
    Returns:
        DataFrame with columns: query, search_engine, region, position, url, title, snippet
        
    Example:
        df = results_to_dataframe(task_result)
        print(df.head())
    """
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("pandas is required for export functionality. Install with: pip install pandas")
    
    rows = []
    
    for query_result in result.queries:
        rows.extend(query_result.to_dataframe_rows())
    
    if not rows:
        logger.warning("No results to export, returning empty DataFrame")
        return pd.DataFrame(columns=[
            'query', 'search_engine', 'region', 'position', 'url', 'title', 'snippet'
        ])
    
    df = pd.DataFrame(rows)
    
    # Ensure consistent column order
    column_order = ['query', 'search_engine', 'region', 'position', 'url', 'title', 'snippet']
    df = df[column_order]
    
    # Sort by query and position
    df = df.sort_values(['query', 'position']).reset_index(drop=True)
    
    logger.info(f"Exported {len(df)} rows to DataFrame")
    return df


def results_to_clean_dataframe(result: TaskResult, deduplicate: bool = True) -> 'pd.DataFrame':
    """
    Convert TaskResult to a clean pandas DataFrame with optional deduplication.
    
    This function provides a cleaner structure by:
    - Removing duplicate URLs within the same query
    - Adding domain extraction
    - Adding result type flags
    
    Args:
        result: TaskResult object from API
        deduplicate: If True, remove duplicate URLs (default: True)
        
    Returns:
        DataFrame with columns: query, search_engine, region, position, url, title, snippet, domain
    """
    try:
        import pandas as pd
        from urllib.parse import urlparse
    except ImportError:
        raise ImportError("pandas is required for export functionality. Install with: pip install pandas")
    
    rows = []
    
    for query_result in result.queries:
        seen_urls = set()
        
        for search_result in query_result.results:
            # Skip duplicates if deduplication is enabled
            if deduplicate and search_result.url in seen_urls:
                logger.debug(f"Skipping duplicate URL: {search_result.url}")
                continue
            
            seen_urls.add(search_result.url)
            
            # Extract domain from URL
            try:
                domain = urlparse(search_result.url).netloc
            except Exception:
                domain = ""
            
            rows.append({
                'query': query_result.query,
                'search_engine': query_result.search_engine,
                'region': query_result.region,
                'position': search_result.position,
                'url': search_result.url,
                'title': search_result.title,
                'snippet': search_result.snippet,
                'domain': domain,
                'is_aggregator': search_result.is_aggregator,
                'is_repeat_url': search_result.is_repeat_url,
                'is_repeat_host': search_result.is_repeat_host
            })
    
    if not rows:
        logger.warning("No results to export, returning empty DataFrame")
        return pd.DataFrame(columns=[
            'query', 'search_engine', 'region', 'position', 'url', 'title', 'snippet',
            'domain', 'is_aggregator', 'is_repeat_url', 'is_repeat_host'
        ])
    
    df = pd.DataFrame(rows)
    
    # Ensure consistent column order
    column_order = [
        'query', 'search_engine', 'region', 'position', 'url', 'title', 'snippet',
        'domain', 'is_aggregator', 'is_repeat_url', 'is_repeat_host'
    ]
    df = df[column_order]
    
    # Sort by query and position
    df = df.sort_values(['query', 'position']).reset_index(drop=True)
    
    logger.info(f"Exported {len(df)} rows to clean DataFrame (deduplicate={deduplicate})")
    return df


def export_to_csv(result: TaskResult, filepath: str, clean: bool = True, **kwargs) -> str:
    """
    Export TaskResult to CSV file.
    
    Args:
        result: TaskResult object from API
        filepath: Path to save CSV file
        clean: If True, use clean dataframe with additional columns (default: True)
        **kwargs: Additional arguments passed to pandas.DataFrame.to_csv()
        
    Returns:
        Path to saved file
        
    Example:
        export_to_csv(task_result, "results.csv", index=False)
    """
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("pandas is required for export functionality. Install with: pip install pandas")
    
    if clean:
        df = results_to_clean_dataframe(result)
    else:
        df = results_to_dataframe(result)
    
    # Set default kwargs
    export_kwargs = {'index': False, 'encoding': 'utf-8'}
    export_kwargs.update(kwargs)
    
    df.to_csv(filepath, **export_kwargs)
    logger.info(f"Exported {len(df)} rows to CSV: {filepath}")
    
    return filepath


def export_to_excel(result: TaskResult, filepath: str, sheet_name: str = "Results") -> str:
    """
    Export TaskResult to Excel file.
    
    Args:
        result: TaskResult object from API
        filepath: Path to save Excel file
        sheet_name: Name of the sheet (default: "Results")
        
    Returns:
        Path to saved file
        
    Example:
        export_to_excel(task_result, "results.xlsx", sheet_name="Yandex Results")
    """
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("pandas is required for export functionality. Install with: pip install pandas")
    
    df = results_to_clean_dataframe(result)
    
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    logger.info(f"Exported {len(df)} rows to Excel: {filepath}")
    return filepath


def analyze_results(result: TaskResult) -> Dict[str, Any]:
    """
    Generate analysis statistics for task results.
    
    Args:
        result: TaskResult object from API
        
    Returns:
        Dictionary with analysis statistics
        
    Example:
        stats = analyze_results(task_result)
        print(f"Total results: {stats['total_results']}")
    """
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("pandas is required for export functionality. Install with: pip install pandas")
    
    df = results_to_clean_dataframe(result, deduplicate=False)
    
    if df.empty:
        return {
            'total_results': 0,
            'total_queries': 0,
            'unique_urls': 0,
            'unique_domains': 0,
            'aggregator_count': 0,
            'repeat_url_count': 0,
            'repeat_host_count': 0
        }
    
    stats = {
        'total_results': len(df),
        'total_queries': df['query'].nunique(),
        'unique_urls': df['url'].nunique(),
        'unique_domains': df['domain'].nunique(),
        'aggregator_count': df['is_aggregator'].sum(),
        'repeat_url_count': df['is_repeat_url'].sum(),
        'repeat_host_count': df['is_repeat_host'].sum()
    }
    
    # Per-query statistics
    query_stats = df.groupby('query').agg({
        'url': 'count',
        'domain': 'nunique',
        'is_aggregator': 'sum'
    }).rename(columns={
        'url': 'result_count',
        'domain': 'unique_domains',
        'is_aggregator': 'aggregator_count'
    })
    
    stats['per_query'] = query_stats.to_dict('index')
    
    logger.info(f"Analysis complete: {stats['total_results']} results across {stats['total_queries']} queries")
    return stats


def merge_results(results: List[TaskResult]) -> 'pd.DataFrame':
    """
    Merge multiple TaskResult objects into a single DataFrame.
    
    Useful for combining results from multiple tasks or batch processing.
    
    Args:
        results: List of TaskResult objects
        
    Returns:
        Combined DataFrame with all results
    """
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("pandas is required for export functionality. Install with: pip install pandas")
    
    if not results:
        logger.warning("No results to merge, returning empty DataFrame")
        return pd.DataFrame(columns=[
            'query', 'search_engine', 'region', 'position', 'url', 'title', 'snippet',
            'domain', 'is_aggregator', 'is_repeat_url', 'is_repeat_host'
        ])
    
    dfs = [results_to_clean_dataframe(r) for r in results]
    combined = pd.concat(dfs, ignore_index=True)
    
    logger.info(f"Merged {len(results)} results into {len(combined)} rows")
    return combined
