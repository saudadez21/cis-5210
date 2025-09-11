# CIS 5210 Artificial Intelligence (2025 Fall)

Instructor: Dr. Chris Callison-Burch

## Course Description

This course investigates algorithms to implement resource-limited knowledge-based agents which sense and act in the world. Topics include, search, machine learning, probabilistic reasoning, natural language processing, knowledge representation and logic. After a brief introduction to the language, programming assignments wil l be in Python.

---

## Quick start

> **Install dependencies first**
>
> (Recommended inside a virtual environment or using [Conda](https://www.anaconda.com/download/success))

```bash
pip install -r requirements.txt
```

---

## `main.py` usage

```bash
# get usage
python main.py -h

# run every registered test once
python main.py --all

# run a subset by keys
python main.py hw1
python main.py hw2
python main.py hw1 hw2
```

**Exit codes**

* `0`: all selected tests ran and passed
* `1`: any failure occurred **or** a requested key had no tests

---

## Code Style

Your code should follow the proper Python style guidelines set forth in PEP 8, which was written in part by the creator of Python. Our autograders will automatically scan your submission for style errors using the pycodestyle library on default settings. If your submission contains any style errors, the autograder will show you some of them and you will not receive these 5 points. You can use pycodestyle or any other tool you like to make sure that your submission conforms to PEP 8 guidelines.

```bash
pycodestyle --show-source --show-pep8 ./homeworks/homework1.py
```

---

## Directory layout

```bash
.
├─ docs/                  # Homework description
│  ├─ README.md
│  ├─ homework1.md
│  └─ homework2.md
├─ homeworks/             # Provided Python files
│  ├─ README.md
│  ├─ __init__.py
│  ├─ homework1.py
│  └─ homework2.py
├─ tests/                 # Test modules
│  ├─ __init__.py
│  ├─ test_hw1.py
│  └─ test_hw2.py
└─ main.py                # CLI entrypoint
```
