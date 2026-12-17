#!/bin/bash
cat > /dev/null
python3 -c "print('B'*120000)" >&2
exit 2
