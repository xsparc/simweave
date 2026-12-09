"""Public native bindings used by the cart adapter."""

from collections.abc import MutableSequence

__version__: str

class MjModel:
    @staticmethod
    def from_xml_string(xml: str) -> MjModel: ...

class MjData:
    ctrl: MutableSequence[float]
    qpos: MutableSequence[float]
    qvel: MutableSequence[float]
    def __init__(self, model: MjModel) -> None: ...

def mj_resetData(model: MjModel, data: MjData) -> None: ...
def mj_forward(model: MjModel, data: MjData) -> None: ...
def mj_step(model: MjModel, data: MjData) -> None: ...
