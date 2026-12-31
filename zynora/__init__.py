"""ZYNORA SDK — import zynora করে সরাসরি ব্যবহার করো।"""
from . import client as _c
from .client import ZynoraError, chat, learn, teach, remember, models


def __getattr__(name):
    if name in ("base_url", "api_key"):
        return getattr(_c, name)
    raise AttributeError(name)


def __setattr__(name, value):
    if name in ("base_url", "api_key"):
        setattr(_c, name, value)
    else:
        globals()[name] = value


__all__ = ["chat", "learn", "teach", "remember", "models", "ZynoraError"]
