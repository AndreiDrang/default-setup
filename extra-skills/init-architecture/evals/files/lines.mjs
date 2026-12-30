export async function countNonblank(lines) {
  let total = 0;
  for await (const line of lines) {
    if (line.trim()) total += 1;
  }
  return total;
}
