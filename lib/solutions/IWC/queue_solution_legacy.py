from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum

# LEGACY CODE ASSET
# RESOLVED on deploy
from solutions.IWC.task_types import TaskSubmission, TaskDispatch

class Priority(IntEnum):
    """Represents the queue ordering tiers observed in the legacy system."""
    HIGH = 1
    NORMAL = 2

@dataclass
class Provider:
    name: str
    base_url: str
    depends_on: list[str]

MAX_TIMESTAMP = datetime.max.replace(tzinfo=None)

COMPANIES_HOUSE_PROVIDER = Provider(
    name="companies_house", base_url="https://fake.companieshouse.co.uk", depends_on=[]
)


CREDIT_CHECK_PROVIDER = Provider(
    name="credit_check",
    base_url="https://fake.creditcheck.co.uk",
    depends_on=["companies_house"],
)


BANK_STATEMENTS_PROVIDER = Provider(
    name="bank_statements", base_url="https://fake.bankstatements.co.uk", depends_on=[]
)

ID_VERIFICATION_PROVIDER = Provider(
    name="id_verification", base_url="https://fake.idv.co.uk", depends_on=[]
)


REGISTERED_PROVIDERS: list[Provider] = [
    BANK_STATEMENTS_PROVIDER,
    COMPANIES_HOUSE_PROVIDER,
    CREDIT_CHECK_PROVIDER,
    ID_VERIFICATION_PROVIDER,
]

# IWC_R5: promote bank_statements when (max_queue_ts - task_ts) >= this many seconds.
STALE_BANK_STATEMENTS_SECONDS = 300


class Queue:
    def __init__(self):
        self._queue = []
        self._enqueue_seq = 0

    def _collect_dependencies(self, task: TaskSubmission) -> list[TaskSubmission]:
        provider = next((p for p in REGISTERED_PROVIDERS if p.name == task.provider), None)
        if provider is None:
            return []

        tasks: list[TaskSubmission] = []
        for dependency in provider.depends_on:
            dependency_task = TaskSubmission(
                provider=dependency,
                user_id=task.user_id,
                timestamp=task.timestamp,
            )
            tasks.extend(self._collect_dependencies(dependency_task))
            tasks.append(dependency_task)
        return tasks

    @staticmethod
    def _priority_for_task(task):
        metadata = task.metadata
        raw_priority = metadata.get("priority", Priority.NORMAL)
        try:
            return Priority(raw_priority)
        except (TypeError, ValueError):
            return Priority.NORMAL

    @staticmethod
    def _earliest_group_timestamp_for_task(task):
        metadata = task.metadata
        return metadata.get("group_earliest_timestamp", MAX_TIMESTAMP)

    @staticmethod
    def _timestamp_for_task(task):
        timestamp = task.timestamp
        if isinstance(timestamp, datetime):
            return timestamp.replace(tzinfo=None)
        if isinstance(timestamp, str):
            return datetime.fromisoformat(timestamp).replace(tzinfo=None)
        return timestamp

    @staticmethod
    def _bank_statements_tail_bucket(task: TaskSubmission, task_count: dict[int, int]) -> int:
        """Sort key tier: non-bank_statements=0; Ro3 bank_statements=1; <3 tasks bank_statements=2."""
        if task.provider != "bank_statements":
            return 0
        if task_count[task.user_id] < 3:
            return 2
        return 1

    @staticmethod
    def _enqueue_order(task: TaskSubmission) -> int:
        """FIFO tie-break: lower value was enqueued earlier."""
        return int(task.metadata.get("enqueue_seq", 0))

    def _enqueue_respecting_dedup(self, task: TaskSubmission) -> None:
        """Append ``task`` while enforcing at most one (user_id, provider); keep earliest timestamp."""
        metadata = task.metadata
        metadata.setdefault("priority", Priority.NORMAL)
        metadata.setdefault("group_earliest_timestamp", MAX_TIMESTAMP)

        key = (task.user_id, task.provider)
        matching = [t for t in self._queue if t.user_id == key[0] and t.provider == key[1]]
        pool = matching + [task]
        winner = min(
            pool,
            key=lambda t: (self._timestamp_for_task(t), 0 if t is not task else 1),
        )
        self._queue[:] = [t for t in self._queue if (t.user_id, t.provider) != key]
        if "enqueue_seq" not in winner.metadata:
            winner.metadata["enqueue_seq"] = self._enqueue_seq
            self._enqueue_seq += 1
        self._queue.append(winner)

    def enqueue(self, item: TaskSubmission) -> int:
        tasks = [*self._collect_dependencies(item), item]

        for task in tasks:
            self._enqueue_respecting_dedup(task)
        return self.size

    def dequeue(self):
        if self.size == 0:
            return None

        user_ids = {task.user_id for task in self._queue}
        task_count = {}
        priority_timestamps = {}
        for user_id in user_ids:
            user_tasks = [t for t in self._queue if t.user_id == user_id]
            earliest_task = min(user_tasks, key=lambda t: self._timestamp_for_task(t))
            priority_timestamps[user_id] = earliest_task.timestamp
            task_count[user_id] = len(user_tasks)

        for task in self._queue:
            metadata = task.metadata
            current_earliest = metadata.get("group_earliest_timestamp", MAX_TIMESTAMP)
            raw_priority = metadata.get("priority")
            try:
                priority_level = Priority(raw_priority)
            except (TypeError, ValueError):
                priority_level = None

            if priority_level is None or priority_level == Priority.NORMAL:
                metadata["group_earliest_timestamp"] = MAX_TIMESTAMP
                if task_count[task.user_id] >= 3:
                    metadata["group_earliest_timestamp"] = priority_timestamps[task.user_id]
                    metadata["priority"] = Priority.HIGH
                else:
                    metadata["priority"] = Priority.NORMAL
            else:
                metadata["group_earliest_timestamp"] = current_earliest
                metadata["priority"] = priority_level

        max_ts_dt = max(self._timestamp_for_task(t) for t in self._queue)
        sensitive_bs: list[TaskSubmission] = []
        min_sensitive_ts = None
        for t in self._queue:
            if t.provider != "bank_statements":
                continue
            ts_t = self._timestamp_for_task(t)
            stale = (max_ts_dt - ts_t).total_seconds()
            if stale >= STALE_BANK_STATEMENTS_SECONDS:
                sensitive_bs.append(t)
                if min_sensitive_ts is None or ts_t < min_sensitive_ts:
                    min_sensitive_ts = ts_t

        sensitive_bs_ids = {id(t) for t in sensitive_bs}
        for t in self._queue:
            t.metadata["time_sensitive_bs"] = id(t) in sensitive_bs_ids

        if not sensitive_bs:
            self._queue.sort(
                key=lambda i: (
                    self._priority_for_task(i),
                    self._earliest_group_timestamp_for_task(i),
                    self._bank_statements_tail_bucket(i, task_count),
                    self._timestamp_for_task(i),
                    Queue._enqueue_order(i),
                )
            )
        else:
            def _sort_key(task: TaskSubmission) -> tuple:
                ts = Queue._timestamp_for_task(task)
                if min_sensitive_ts is not None and ts < min_sensitive_ts:
                    return (
                        0,
                        Queue._priority_for_task(task),
                        Queue._earliest_group_timestamp_for_task(task),
                        Queue._bank_statements_tail_bucket(task, task_count),
                        ts,
                        Queue._enqueue_order(task),
                    )
                is_sensitive = id(task) in sensitive_bs_ids
                if is_sensitive:
                    return (1, 0, ts, Queue._enqueue_order(task))
                return (
                    1,
                    1,
                    Queue._priority_for_task(task),
                    Queue._earliest_group_timestamp_for_task(task),
                    Queue._bank_statements_tail_bucket(task, task_count),
                    ts,
                    Queue._enqueue_order(task),
                )

            self._queue.sort(key=_sort_key)

        task = self._queue.pop(0)
        return TaskDispatch(
            provider=task.provider,
            user_id=task.user_id,
        )

    @property
    def size(self):
        return len(self._queue)

    @property
    def age(self):
        """Seconds between newest and oldest task timestamp; ``0`` if empty or single instant."""
        if len(self._queue) == 0:
            return 0
        timestamps = [self._timestamp_for_task(t) for t in self._queue]
        oldest = min(timestamps)
        newest = max(timestamps)
        return int((newest - oldest).total_seconds())

    def purge(self):
        self._queue.clear()
        self._enqueue_seq = 0
        return True

"""
===================================================================================================

The following code is only to visualise the final usecase.
No changes are needed past this point.

To test the correct behaviour of the queue system, import the `Queue` class directly in your tests.

===================================================================================================

```python
import asyncio
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(queue_worker())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        logger.info("Queue worker cancelled on shutdown.")


app = FastAPI(lifespan=lifespan)
queue = Queue()


@app.get("/")
def read_root():
    return {
        "registered_providers": [
            {"name": p.name, "base_url": p.base_url} for p in registered_providers
        ]
    }


class DataRequest(BaseModel):
    user_id: int
    providers: list[str]


@app.post("/fetch_customer_data")
def fetch_customer_data(data: DataRequest):
    provider_names = [p.name for p in registered_providers]

    for provider in data.providers:
        if provider not in provider_names:
            logger.warning(f"Provider {provider} doesn't exists. Skipping")
            continue

        queue.enqueue(
            TaskSubmission(
                provider=provider,
                user_id=data.user_id,
                timestamp=datetime.now(),
            )
        )

    return {"status": f"{len(data.providers)} Task(s) added to queue"}


async def queue_worker():
    while True:
        if queue.size == 0:
            await asyncio.sleep(1)
            continue

        task = queue.dequeue()
        if not task:
            continue

        logger.info(f"Processing task: {task}")
        await asyncio.sleep(2)
        logger.info(f"Finished task: {task}")
```
"""

