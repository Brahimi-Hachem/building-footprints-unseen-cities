"""PyTorch lives in the training environment (Linux). Without it, skip the network tests."""

from importlib.util import find_spec

if find_spec("torch") is None:
    collect_ignore = ["test_model.py"]
