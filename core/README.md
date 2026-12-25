# Detection engine

The historical prototype is a Bash process that tails an Xtream/Nginx error log, counts occurrences per IP in a rolling window, and adds an address to `floodset4` after a threshold is reached.

The original complete source is not currently available for exact recovery. Reimplement and test the parser against the target server's real log format before releasing an engine file. Avoid treating every log line containing an IPv4 address as an attack.
