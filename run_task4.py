import asyncio
from app.models.db import init_db
from app.services.router import route, orchestrate
from app.views.output import Report

TESTS = {
    "refund": ["I want a refund for order 1042", "Give me my money back", "My item is damaged"],
    "order-status": ["Where is my order 1043?", "Track my parcel", "When will it arrive?"],
    "general-info": ["What are your store timings?", "Do you ship to Chennai?", "Which payments do you accept?"],
}

async def main():
    init_db(reset=True)
    out = Report("task4_router_output.txt")
    correct = 0
    for expected, texts in TESTS.items():
        for t in texts:
            got = route(t)
            correct += got == expected
            out(f"{t!r:40} -> {got} {'OK' if got == expected else 'WRONG'}")
    out(f"Routing accuracy {correct}/9")
    out("\nParallel sub-tasks, aggregated answer:")
    out(await orchestrate(1042))
    out.save()

asyncio.run(main())
