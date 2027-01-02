"""Custom mkdocs extension to inherit the `Attributes:` section of the base class."""  # noqa: INP001

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from griffe import Class, DocstringSectionKind, Extension  # pyrefly: ignore[implicit-reexport]

if TYPE_CHECKING:
    from typing import Any

    from griffe import DocstringAttribute, GriffeLoader, Module, Object  # pyrefly: ignore[implicit-reexport]


def _inherit_attributes(obj: Object) -> None:  # noqa: C901
    if obj.is_module:
        for member in obj.members.values():
            if not member.is_alias:
                _inherit_attributes(cast("Object", member))

    if obj.is_class:
        parent_attributes: list[DocstringAttribute] = []
        for parent in cast("Class", obj).mro():
            if parent.docstring is not None:
                for section in parent.docstring.parsed:
                    if section.kind is DocstringSectionKind.attributes:
                        parent_attributes.extend(section.value)

        if obj.docstring is not None:
            for section in obj.docstring.parsed:
                if section.kind is DocstringSectionKind.attributes:
                    section_names: list[str] = [s.name for s in section.value]
                    section.value.extend(pa for pa in parent_attributes if pa.name not in section_names)
                    section.value.sort(key=_sorter)


def _sorter(a: DocstringAttribute) -> str:
    return a.name


class InheritAttributes(Extension):
    """Custom mkdocs extension to inherit the `Attributes:` section of the base class."""

    def on_package(self, *, pkg: Module, loader: GriffeLoader, **kwargs: Any) -> None:  # pyrefly: ignore[unused-parameter]  # ty: ignore[missing-override-decorator]  # noqa: ANN401, ARG002
        """Inherit the Attributes section from parent classes after the whole package is loaded."""
        return _inherit_attributes(pkg)
