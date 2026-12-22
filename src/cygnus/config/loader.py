"""Bounded YAML loading with errors safe for CLI display."""

from enum import StrEnum
from pathlib import Path

import yaml
from pydantic import ValidationError
from yaml.events import AliasEvent
from yaml.nodes import MappingNode, Node

from cygnus.config.models import CygnusConfig

MAX_CONFIG_BYTES = 64 * 1024


class ConfigErrorCode(StrEnum):
    NOT_FOUND = "config_not_found"
    UNREADABLE = "config_unreadable"
    TOO_LARGE = "config_too_large"
    INVALID_YAML = "config_invalid_yaml"
    INVALID_FIELDS = "config_invalid_fields"


_ERROR_HINTS = {
    ConfigErrorCode.NOT_FOUND: "Copy .cygnus.example.yml or pass an existing file with --config.",
    ConfigErrorCode.UNREADABLE: "Pass a readable local YAML file with --config.",
    ConfigErrorCode.TOO_LARGE: "Reduce the YAML configuration to at most 64 KiB.",
    ConfigErrorCode.INVALID_YAML: "Use UTF-8 YAML with unique string keys and no aliases.",
    ConfigErrorCode.INVALID_FIELDS: (
        "Compare the fields and value types with .cygnus.example.yml. "
        "Supply credentials outside YAML."
    ),
}


class ConfigError(Exception):
    def __init__(self, code: ConfigErrorCode, section: str | None = None) -> None:
        self.code = code
        # Only schema-defined section names can be interpolated into the safe message.
        self.section = section if section in CygnusConfig.model_fields else None
        hint = _ERROR_HINTS[code]
        super().__init__(f"Check the {self.section} section. {hint}" if self.section else hint)


class _ConfigLoader(yaml.SafeLoader):
    def compose_node(self, parent: Node | None, index: int) -> Node | None:
        if self.check_event(AliasEvent):
            raise yaml.YAMLError("Configuration aliases are not supported.")
        return super().compose_node(parent, index)

    def construct_mapping(self, node: MappingNode, deep: bool = False) -> dict[object, object]:
        if not isinstance(node, MappingNode):
            raise yaml.YAMLError("Expected a configuration mapping.")
        # A duplicate key could silently override the explicitly authorized provider.
        keys: set[str] = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node)
            if not isinstance(key, str) or key in keys:
                raise yaml.YAMLError("Configuration requires unique string keys.")
            keys.add(key)
        return super().construct_mapping(node, deep=deep)


def load_config(path: Path) -> CygnusConfig:
    try:
        if not path.is_file():
            if path.exists():
                raise ConfigError(ConfigErrorCode.UNREADABLE)
            raise ConfigError(ConfigErrorCode.NOT_FOUND)
        with path.open("rb") as config_file:
            raw = config_file.read(MAX_CONFIG_BYTES + 1)
    except FileNotFoundError:
        raise ConfigError(ConfigErrorCode.NOT_FOUND) from None
    except (OSError, ValueError):
        raise ConfigError(ConfigErrorCode.UNREADABLE) from None

    if len(raw) > MAX_CONFIG_BYTES:
        raise ConfigError(ConfigErrorCode.TOO_LARGE)

    try:
        data: object = yaml.load(raw.decode("utf-8-sig"), Loader=_ConfigLoader)
    except (UnicodeError, yaml.YAMLError, RecursionError, ValueError, OverflowError):
        raise ConfigError(ConfigErrorCode.INVALID_YAML) from None

    try:
        return CygnusConfig.model_validate(data)
    except ValidationError as error:
        location = error.errors(include_input=False, include_context=False)[0]["loc"]
        section = location[0] if location and isinstance(location[0], str) else None
        raise ConfigError(ConfigErrorCode.INVALID_FIELDS, section) from None
