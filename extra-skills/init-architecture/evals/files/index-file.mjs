export async function indexFile(index, event) {
  await index.put(event.id, { searchable: true });
}
