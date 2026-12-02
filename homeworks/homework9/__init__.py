import sys

from .. import use_local_homework
from . import homework9_data

# The Canvas starter and plots import the dataset by its filename.
sys.modules.setdefault("homework9_data", homework9_data)

use_local_homework(__name__, __path__)
