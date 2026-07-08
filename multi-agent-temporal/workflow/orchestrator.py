from __future__ import annotations

from temporalio import workflow
from temporalio.common import RetryPolicy
from datetime import timedelta


@workflow.defn
class MultiAgentWorkflow:
    @workflow.run
    async def run(self, task: str) -> dict:
        workflow_id = workflow.info().workflow_id

        # Planner
        plan = await workflow.execute_activity(
            "planner.plan",
            task,
            start_to_close=timedelta(seconds=30),
            retry_policy=RetryPolicy(maximum_attempts=3),
        )

        # Executor: run steps sequentially
        results = {"steps": []}
        for step in plan.get("steps", []):
            step["workflow_id"] = workflow_id
            res = await workflow.execute_activity(
                "executor.execute",
                step,
                start_to_close=timedelta(seconds=120),
                heartbeat_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(maximum_attempts=3),
            )
            results["steps"].append(res)

        results["workflow_id"] = workflow_id

        # Reviewer
        reviewed = await workflow.execute_activity(
            "reviewer.review",
            results,
            start_to_close=timedelta(seconds=30),
            retry_policy=RetryPolicy(maximum_attempts=2),
        )

        return {"plan": plan, "results": results, "review": reviewed}
