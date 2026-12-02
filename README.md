# CIS 5210 · Artificial Intelligence

Fall 2025 homework handouts and local tests for HW1-HW9 and the optional
Logical Agents homework.

[Browse the assignment index](docs/README.md)

## Set up a local environment

Run the commands from the repository root with Python 3.12 or newer. To create
the environment with [uv](https://docs.astral.sh/uv/pip/environments/):

```sh
uv venv --python 3.12
uv pip install --python .venv -r requirements.txt
```

To use standard-library `venv`, run `python -m venv .venv` with an installed
Python 3.12 or newer (`python3` on systems where that is its command name).
Activate it as shown below, then run `python -m pip install -r requirements.txt`.

Activate the environment in each terminal before running the examples.

| Shell | Command |
| --- | --- |
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
| macOS/Linux (bash or zsh) | `source .venv/bin/activate` |

For HW1's part-of-speech tests, install the NLTK data into the local environment.

```sh
python -m nltk.downloader -d .venv/nltk_data stopwords punkt_tab averaged_perceptron_tagger_eng
```

## Run the tests

Complete the starter in its [assignment folder](homeworks/). From the
repository root, pass the test file for the assignment you're working on
to pytest.

```sh
python -m pytest tests/test_hw4.py
python -m pytest tests/test_logical_agents.py
```

After completing all the assignments, run `python -m pytest` to check
HW1-HW9 and the optional Logical Agents homework together.

## Run the demos

The GUIs need a Python installation with Tkinter. Run `python -m tkinter` to
check for it. Enter the assignment folder and run its script with the
arguments in the [handout](docs/README.md). For example, to open HW7 Gridworld
from the repository root, run

```sh
cd homeworks/homework7
python gridworld.py book
```

See the [HW9 handout](docs/homework9.md#2-applications-60-points) for its
plotting commands.
