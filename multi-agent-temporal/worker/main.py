from __future__ import annotations

import asyncio

# Import temporalio lazily inside run_worker so unit tests and linters can run without the SDK installed
from config.settings import settings
from utils.logging_config import configure_logging

from workflow.orchestrator import MultiAgentWorkflow

# activities
from activities import planner, executor, reviewer  # type: ignore


async def run_worker():
    configure_logging()
    from temporalio.client import Client
    from temporalio.worker import Worker

    client = await Client.connect(f"{settings.TEMPORAL_HOST}:{settings.TEMPORAL_PORT}")
    worker = Worker(
        client,
        task_queue=settings.TASK_QUEUE,
        workflows=[MultiAgentWorkflow],
        activities=[planner.plan, executor.execute, reviewer.review],
    )
    await worker.run()


def main():
    asyncio.run(run_worker())


if __name__ == "__main__":
    main()
