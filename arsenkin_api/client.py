"""
Main client for Arsenkin.ru API integration.
"""

import asyncio
import time
import logging
from typing import List, Optional, Dict, Any, Union
from dataclasses import asdict

import httpx

from .models import (
    SearchEngine,
    TaskStatus,
    TaskResponse,
    TaskStatusResponse,
    TaskResult,
    QueryResult,
    SearchResult
)

logger = logging.getLogger(__name__)


class ArsenkinAPIError(Exception):
    """Base exception for Arsenkin API errors."""
    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ArsenkinAuthError(ArsenkinAPIError):
    """Authentication error."""
    pass


class ArsenkinTaskError(ArsenkinAPIError):
    """Task processing error."""
    pass


class ArsenkinTimeoutError(ArsenkinAPIError):
    """Task timeout error."""
    pass


class ArsenkinClient:
    """
    Client for Arsenkin.ru API integration.
    
    Supports:
    - Yandex XML, Desktop, Mobile
    - Google Desktop, Mobile
    - YouTube
    
    Example:
        client = ArsenkinClient(api_key="your-api-key")
        result = await client.get_checktop(
            queries=["example query"],
            search_engines=[{"type": 1, "region": 213}],
            depth=10
        )
    """
    
    BASE_URL = "https://arsenkin.ru/api/tools"
    DEFAULT_TIMEOUT = 300  # 5 minutes
    POLL_INTERVAL = 5  # seconds
    
    def __init__(
        self,
        api_key: str,
        timeout: int = DEFAULT_TIMEOUT,
        poll_interval: int = POLL_INTERVAL,
        httpx_client: Optional[httpx.AsyncClient] = None
    ):
        """
        Initialize ArsenkinClient.
        
        Args:
            api_key: Your Arsenkin.ru API key
            timeout: Default timeout for task polling in seconds
            poll_interval: Interval between status checks in seconds
            httpx_client: Optional custom httpx.AsyncClient
        """
        self.api_key = api_key
        self.timeout = timeout
        self.poll_interval = poll_interval
        
        self._client = httpx_client or httpx.AsyncClient(
            timeout=httpx.Timeout(30.0, connect=10.0),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
        )
        self._owns_client = httpx_client is None
        
        logger.info(f"ArsenkinClient initialized with timeout={timeout}s, poll_interval={poll_interval}s")
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
    
    async def close(self):
        """Close the HTTP client."""
        if self._owns_client:
            await self._client.aclose()
            logger.debug("HTTP client closed")
    
    def _handle_response(self, response: httpx.Response) -> Dict[str, Any]:
        """Handle HTTP response and raise appropriate exceptions."""
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise ArsenkinAuthError("Invalid API key or authentication failed", 401)
            elif e.response.status_code == 400:
                error_data = e.response.json() if e.response.headers.get("content-type") == "application/json" else {}
                raise ArsenkinAPIError(f"Bad request: {error_data.get('message', str(e))}", 400)
            elif e.response.status_code >= 500:
                raise ArsenkinAPIError(f"Server error: {e.response.status_code}", e.response.status_code)
            else:
                raise ArsenkinAPIError(f"HTTP error: {e.response.status_code}", e.response.status_code)
        
        if response.headers.get("content-type") == "application/json":
            return response.json()
        else:
            logger.warning(f"Unexpected content type: {response.headers.get('content-type')}")
            return {}
    
    async def _submit_task(self, payload: Dict[str, Any]) -> str:
        """
        Submit a task with the given payload.
        
        Args:
            payload: JSON payload for the API request
            
        Returns:
            Task ID for tracking
            
        Raises:
            ArsenkinAPIError: If submission fails
        """
        logger.info(f"Submitting task with payload: {payload}")
        
        try:
            response = await self._client.post(
                f"{self.BASE_URL}/check-top",
                json=payload
            )
            data = self._handle_response(response)
            task_response = TaskResponse.from_api_response(data)
            
            if task_response.status == TaskStatus.FAILED:
                raise ArsenkinTaskError(f"Task submission failed: {task_response.message}")
            
            logger.info(f"Task submitted successfully: {task_response.task_id}")
            return task_response.task_id
            
        except httpx.RequestError as e:
            raise ArsenkinAPIError(f"Network error during submission: {str(e)}")
    
    async def _check_status(self, task_id: str) -> TaskStatusResponse:
        """
        Check the status of a task.
        
        Args:
            task_id: Task ID to check
            
        Returns:
            TaskStatusResponse with current status
            
        Raises:
            ArsenkinAPIError: If status check fails
        """
        logger.debug(f"Checking status for task: {task_id}")
        
        try:
            response = await self._client.post(
                f"{self.BASE_URL}/check",
                json={"task_id": task_id}
            )
            data = self._handle_response(response)
            return TaskStatusResponse.from_api_response(data)
            
        except httpx.RequestError as e:
            raise ArsenkinAPIError(f"Network error during status check: {str(e)}")
    
    async def _get_result(self, task_id: str) -> TaskResult:
        """
        Get the complete result for a task.
        
        Args:
            task_id: Task ID to retrieve results for
            
        Returns:
            TaskResult with all query results
            
        Raises:
            ArsenkinAPIError: If result retrieval fails
        """
        logger.debug(f"Retrieving results for task: {task_id}")
        
        try:
            response = await self._client.get(
                f"{self.BASE_URL}/get",
                params={"task_id": task_id}
            )
            data = self._handle_response(response)
            return TaskResult.from_api_response(data)
            
        except httpx.RequestError as e:
            raise ArsenkinAPIError(f"Network error during result retrieval: {str(e)}")
    
    async def _wait_for_result(
        self,
        task_id: str,
        timeout: Optional[int] = None,
        poll_interval: Optional[int] = None
    ) -> TaskResult:
        """
        Wait for a task to complete and return results.
        
        Args:
            task_id: Task ID to wait for
            timeout: Maximum wait time in seconds (default: self.timeout)
            poll_interval: Interval between checks in seconds (default: self.poll_interval)
            
        Returns:
            TaskResult when task completes
            
        Raises:
            ArsenkinTimeoutError: If task doesn't complete within timeout
            ArsenkinTaskError: If task fails
        """
        timeout = timeout or self.timeout
        poll_interval = poll_interval or self.poll_interval
        
        start_time = time.time()
        logger.info(f"Waiting for task {task_id} (timeout={timeout}s)")
        
        while True:
            elapsed = time.time() - start_time
            
            if elapsed > timeout:
                raise ArsenkinTimeoutError(
                    f"Task {task_id} did not complete within {timeout} seconds"
                )
            
            status = await self._check_status(task_id)
            logger.debug(f"Task {task_id} status: {status.status.value}, progress: {status.progress}%")
            
            if status.status == TaskStatus.COMPLETED:
                logger.info(f"Task {task_id} completed after {elapsed:.1f}s")
                return await self._get_result(task_id)
            
            elif status.status == TaskStatus.FAILED:
                raise ArsenkinTaskError(f"Task {task_id} failed: {status.message}")
            
            # Wait before next poll
            await asyncio.sleep(poll_interval)
    
    async def get_checktop(
        self,
        queries: List[str],
        search_engines: List[Dict[str, int]],
        depth: int = 10,
        is_snippet: bool = False,
        noreask: bool = False,
        wait: bool = True,
        timeout: Optional[int] = None,
        **kwargs
    ) -> Union[TaskResult, str]:
        """
        Execute the check-top tool to analyze SERP positions.
        
        This method submits a task to analyze search engine results pages for the given
        queries across specified search engines and regions.
        
        Args:
            queries: List of search queries to analyze (e.g., ["seo tools", "keyword research"])
            search_engines: List of search engine configurations, each with type and region.
                           Format: [{"type": 1, "region": 213}, ...]
                           Where type corresponds to search engine (1=Yandex, 2=Google, etc.)
                           and region is the numeric region code (e.g., 213=Moscow)
            depth: Number of top positions to analyze (default: 10)
            is_snippet: Whether to include snippets in results (default: False)
            noreask: Whether to disable re-asking/clarification (default: False)
            wait: Whether to wait for task completion (default: True).
                 If False, returns task_id immediately
            timeout: Maximum wait time in seconds (only used if wait=True)
            **kwargs: Additional parameters to pass to the API
            
        Returns:
            If wait=True: TaskResult with complete analysis results
            If wait=False: Task ID string for later retrieval
            
        Raises:
            ArsenkinAPIError: If API request fails
            ArsenkinTimeoutError: If task doesn't complete within timeout (when wait=True)
            ArsenkinTaskError: If task processing fails
            
        Example:
            >>> client = ArsenkinClient(api_key="your-api-key")
            >>> result = await client.get_checktop(
            ...     queries=["python tutorial", "django rest framework"],
            ...     search_engines=[{"type": 1, "region": 213}],  # Yandex Moscow
            ...     depth=10,
            ...     is_snippet=True
            ... )
            >>> print(f"Analyzed {len(result.queries)} queries")
        """
        # Build the JSON payload according to API documentation
        payload = {
            "tools_name": "check-top",
            "data": {
                "queries": queries,
                "se": search_engines,
                "depth": depth,
                "is_snippet": is_snippet,
                "noreask": noreask,
                **kwargs
            }
        }
        
        logger.info(
            f"get_checktop: {len(queries)} queries, "
            f"{len(search_engines)} search engines, depth={depth}"
        )
        
        # Submit the task
        task_id = await self._submit_task(payload)
        
        # Wait for completion if requested
        if wait:
            return await self._wait_for_result(task_id, timeout=timeout)
        
        return task_id
    
    async def submit_task(
        self,
        queries: Union[str, List[str]],
        search_engine: Union[SearchEngine, str],
        region: Optional[str] = None,
        depth: int = 100,
        **kwargs
    ) -> str:
        """
        Submit a new task for processing (legacy method).
        
        Args:
            queries: Single query string or list of queries
            search_engine: Search engine to use (SearchEngine enum or string)
            region: Optional region for search (e.g., "moscow", "spb")
            depth: Number of results to fetch (default 100)
            **kwargs: Additional parameters to pass to the API
            
        Returns:
            Task ID for tracking
            
        Raises:
            ArsenkinAPIError: If submission fails
        """
        if isinstance(queries, str):
            queries = [queries]
        
        if isinstance(search_engine, SearchEngine):
            search_engine = search_engine.value
        
        payload = {
            "queries": queries,
            "search_engine": search_engine,
            "depth": depth,
            **kwargs
        }
        
        if region:
            payload["region"] = region
        
        logger.info(f"Submitting task with {len(queries)} queries, engine={search_engine}, region={region}")
        
        return await self._submit_task(payload)
    
    async def check_status(self, task_id: str) -> TaskStatusResponse:
        """
        Check the status of a task (legacy method).
        
        Args:
            task_id: Task ID to check
            
        Returns:
            TaskStatusResponse with current status
            
        Raises:
            ArsenkinAPIError: If status check fails
        """
        return await self._check_status(task_id)
    
    async def get_result(self, task_id: str) -> TaskResult:
        """
        Get the complete result for a task (legacy method).
        
        Args:
            task_id: Task ID to retrieve results for
            
        Returns:
            TaskResult with all query results
            
        Raises:
            ArsenkinAPIError: If result retrieval fails
        """
        return await self._get_result(task_id)
    
    async def wait_for_result(
        self,
        task_id: str,
        timeout: Optional[int] = None,
        poll_interval: Optional[int] = None
    ) -> TaskResult:
        """
        Wait for a task to complete and return results (legacy method).
        
        Args:
            task_id: Task ID to wait for
            timeout: Maximum wait time in seconds (default: self.timeout)
            poll_interval: Interval between checks in seconds (default: self.poll_interval)
            
        Returns:
            TaskResult when task completes
            
        Raises:
            ArsenkinTimeoutError: If task doesn't complete within timeout
            ArsenkinTaskError: If task fails
        """
        return await self._wait_for_result(task_id, timeout=timeout, poll_interval=poll_interval)
    
    async def submit_and_wait(
        self,
        queries: Union[str, List[str]],
        search_engine: Union[SearchEngine, str],
        region: Optional[str] = None,
        timeout: Optional[int] = None,
        **kwargs
    ) -> TaskResult:
        """
        Submit a task and wait for results (legacy method).
        
        Convenience method that combines submit_task and wait_for_result.
        
        Args:
            queries: Single query string or list of queries
            search_engine: Search engine to use
            region: Optional region for search
            timeout: Maximum wait time in seconds
            **kwargs: Additional parameters for submit_task
            
        Returns:
            TaskResult with all query results
        """
        task_id = await self.submit_task(
            queries=queries,
            search_engine=search_engine,
            region=region,
            **kwargs
        )
        return await self.wait_for_result(task_id, timeout=timeout)
    
    async def get_results_dataframe(self, task_id: str):
        """
        Get task results as a pandas DataFrame.
        
        Args:
            task_id: Task ID to retrieve
            
        Returns:
            pandas DataFrame with columns: query, search_engine, region, position, url, title, snippet
        """
        from .export import results_to_dataframe
        
        result = await self.get_result(task_id)
        return results_to_dataframe(result)
    
    async def submit_and_get_dataframe(
        self,
        queries: Union[str, List[str]],
        search_engine: Union[SearchEngine, str],
        region: Optional[str] = None,
        timeout: Optional[int] = None,
        **kwargs
    ):
        """
        Submit a task and return results as a pandas DataFrame (legacy method).
        
        Args:
            queries: Single query string or list of queries
            search_engine: Search engine to use
            region: Optional region for search
            timeout: Maximum wait time in seconds
            **kwargs: Additional parameters
            
        Returns:
            pandas DataFrame with results
        """
        from .export import results_to_dataframe
        
        result = await self.submit_and_wait(
            queries=queries,
            search_engine=search_engine,
            region=region,
            timeout=timeout,
            **kwargs
        )
        return results_to_dataframe(result)
