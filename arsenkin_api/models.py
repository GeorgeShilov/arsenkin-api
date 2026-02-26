"""
Data models for Arsenkin.ru API integration.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SearchEngine(Enum):
    """Supported search engines."""
    YANDEX_XML = "yandex-xml"
    YANDEX_DESKTOP = "yandex-desktop"
    YANDEX_MOBILE = "yandex-mobile"
    GOOGLE_DESKTOP = "google-desktop"
    GOOGLE_MOBILE = "google-mobile"
    YOUTUBE = "youtube"


class TaskStatus(Enum):
    """Task processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class SearchResult:
    """Represents a single search result."""
    position: int
    url: str
    title: str
    snippet: str
    domain: Optional[str] = None
    is_aggregator: bool = False
    is_repeat_url: bool = False
    is_repeat_host: bool = False
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any], position: int) -> 'SearchResult':
        """Create SearchResult from API response data."""
        return cls(
            position=position,
            url=data.get('url', ''),
            title=data.get('title', ''),
            snippet=data.get('snippet', ''),
            domain=data.get('domain'),
            is_aggregator=data.get('is_aggregator', False),
            is_repeat_url=data.get('is_repeat_url', False),
            is_repeat_host=data.get('is_repeat_host', False)
        )


@dataclass
class QueryResult:
    """Results for a single query."""
    query: str
    search_engine: str
    region: Optional[str]
    results: List[SearchResult] = field(default_factory=list)
    total_results: Optional[int] = None
    
    def to_dataframe_rows(self) -> List[Dict[str, Any]]:
        """Convert to list of dicts suitable for DataFrame creation."""
        rows = []
        for result in self.results:
            rows.append({
                'query': self.query,
                'search_engine': self.search_engine,
                'region': self.region,
                'position': result.position,
                'url': result.url,
                'title': result.title,
                'snippet': result.snippet
            })
        return rows


@dataclass
class TaskResponse:
    """Response from task submission."""
    task_id: str
    status: TaskStatus
    message: Optional[str] = None
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'TaskResponse':
        """Create TaskResponse from API response."""
        status_str = data.get('status', 'pending').lower()
        try:
            status = TaskStatus(status_str)
        except ValueError:
            logger.warning(f"Unknown status: {status_str}, defaulting to PENDING")
            status = TaskStatus.PENDING
            
        return cls(
            task_id=data.get('task_id', ''),
            status=status,
            message=data.get('message')
        )


@dataclass
class TaskStatusResponse:
    """Response from task status check."""
    task_id: str
    status: TaskStatus
    progress: Optional[int] = None
    message: Optional[str] = None
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'TaskStatusResponse':
        """Create TaskStatusResponse from API response."""
        status_str = data.get('status', 'pending').lower()
        try:
            status = TaskStatus(status_str)
        except ValueError:
            logger.warning(f"Unknown status: {status_str}, defaulting to PENDING")
            status = TaskStatus.PENDING
            
        return cls(
            task_id=data.get('task_id', ''),
            status=status,
            progress=data.get('progress'),
            message=data.get('message')
        )


@dataclass
class TaskResult:
    """Complete task result with all query results."""
    task_id: str
    status: TaskStatus
    queries: List[QueryResult] = field(default_factory=list)
    created_at: Optional[str] = None
    completed_at: Optional[str] = None
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'TaskResult':
        """Create TaskResult from API response."""
        status_str = data.get('status', 'pending').lower()
        try:
            status = TaskStatus(status_str)
        except ValueError:
            logger.warning(f"Unknown status: {status_str}, defaulting to PENDING")
            status = TaskStatus.PENDING
        
        queries = []
        results_data = data.get('results', [])
        
        for query_data in results_data:
            query_result = QueryResult(
                query=query_data.get('query', ''),
                search_engine=query_data.get('search_engine', ''),
                region=query_data.get('region'),
                total_results=query_data.get('total_results')
            )
            
            # Parse results
            items = query_data.get('items', [])
            for idx, item in enumerate(items, start=1):
                search_result = SearchResult.from_api_response(item, idx)
                query_result.results.append(search_result)
            
            queries.append(query_result)
        
        return cls(
            task_id=data.get('task_id', ''),
            status=status,
            queries=queries,
            created_at=data.get('created_at'),
            completed_at=data.get('completed_at')
        )
