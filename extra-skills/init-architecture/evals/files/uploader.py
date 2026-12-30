from publish import announce


def register(router, files, bus):
    @router.post('/upload')
    async def upload(request):
        key = await files.save(request.body)
        if request.headers.get('X-Index') == 'yes':
            await announce(bus, key)
        return {'key': key}
