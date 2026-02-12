"""Allow running the build pipeline with: python -m mistaber.dsl"""

import sys

from mistaber.dsl.build import main

sys.exit(main())
