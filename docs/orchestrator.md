1. An orchestrator receives the request, plans the sub-tasks and owns the run state.
2. Sub-agents: research (read-only), refund decision, email writer, order status.
3. Each sub-agent gets only the tools it needs; only the refund agent can request issue_refund.
4. Independent sub-tasks run with asyncio.gather and the orchestrator merges the results.
5. Worth it when tasks are independent, need different tools or permissions, or prompts grow too large.
6. Not worth it for a short linear flow like one refund: more cost, latency and debugging.
