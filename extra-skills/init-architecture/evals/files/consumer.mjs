export function registerConsumer(queue, reports, storage) {
  queue.subscribe('export.requested', async (job) => {
    const file = await reports.generateReport(job);
    await storage.put(job.key, file);
  });
}
