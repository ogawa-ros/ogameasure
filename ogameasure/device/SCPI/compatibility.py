class ReferenceSourceCompatibility:
    """Shared API for devices that can select and check a reference source."""

    def use_internal_reference_source(self) -> None:
        self.ref_source_set("INT")

    def use_external_reference_source(self) -> None:
        self.ref_source_set("EXT")

    def reference_source_query(self) -> str:
        return self.ref_source_query()

    def check_reference_status(self) -> bool:
        return bool(self.ref_locked_query())
