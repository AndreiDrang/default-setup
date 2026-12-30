import { indexFile } from './index-file.mjs';

export function register(bus, index) {
  bus.subscribe('file.v1', event => indexFile(index, event));
}
