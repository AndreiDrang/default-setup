import json
import sys

for line in sys.stdin:
    event = json.loads(line)
    print(json.dumps({'id': event['id'], 'size': len(line)}))
