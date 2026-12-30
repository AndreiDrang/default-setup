import { createInterface } from 'node:readline';
import { countNonblank } from './lines.mjs';

const input = createInterface({ input: process.stdin });
process.stdout.write(`${await countNonblank(input)}\n`);
