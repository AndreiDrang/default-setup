async def announce(bus, key):
    await bus.publish('file.v2', {'key': key})
