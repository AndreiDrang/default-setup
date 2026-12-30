# Architecture

The command counts nonblank lines on standard input and prints the total to standard output.

## From input to result

`count.mjs` opens the stdin line reader and passes it to `countNonblank` in `lines.mjs`. The counting function skips whitespace-only lines and returns a total. The command prints it.

<!-- Keep this example small. -->
