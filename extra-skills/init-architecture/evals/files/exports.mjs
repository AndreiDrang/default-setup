export function registerExports(router, queue, reports) {
  router.post('/exports', async (request, response) => {
    if (request.body.format === 'csv') {
      const file = await reports.generateReport(request.body);
      return response.status(200).send(file);
    }
    await queue.publish('export.requested', request.body);
    return response.status(202).end();
  });
}
