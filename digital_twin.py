"""Streamlit custom-component adapter for the interactive Three.js twin."""

from pathlib import Path
from typing import Any

import streamlit as st


_COMPONENT_SCRIPT = Path(__file__).with_name("digital_twin.js").read_text(encoding="utf-8")
_CONVEYOR_COMPONENT = st.components.v2.component(
    "conveyor_threejs_digital_twin",
    html="<div class='conveyor-threejs-root'></div>",
    js=_COMPONENT_SCRIPT,
    isolate_styles=True,
)


def render_digital_twin(
    telemetry: dict[str, Any],
    *,
    running: bool,
    paused: bool,
    theme: str,
    key: str,
    height: int = 480,
) -> None:
    """Render a stable Three.js scene and pass it the latest simulator row."""
    data = {
        **telemetry,
        "running": running,
        "paused": paused,
        "motion_enabled": running and not paused,
        "theme": theme,
    }
    _CONVEYOR_COMPONENT(
        data=data,
        key=key,
        width="stretch",
        height=height,
    )
