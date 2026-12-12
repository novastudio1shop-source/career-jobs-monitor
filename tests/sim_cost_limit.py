"""Simulate a buyer's max-cost limit: the SDK stores/charges only 10 of a batch."""
import asyncio, json, os, sys
sys.path.insert(0, os.getcwd())
from apify import Actor
from apify._charging import ChargeResult
import src.main as m

real_push = Actor.push_data
async def limited_push(data, charged_event_name=None):
    await real_push(data[:10])
    return ChargeResult(event_charge_limit_reached=True, charged_count=10, chargeable_within_limit={})
mode = sys.argv[1]
if mode == "limit":
    Actor.push_data = limited_push
asyncio.run(m.main())
