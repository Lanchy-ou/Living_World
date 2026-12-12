"""Optional row-major elevations and stamina cost for uphill travel."""

from pydantic import PositiveInt

from ..protocol import ProtocolModel, Terrain


class Relief(ProtocolModel):
    elevations: tuple[tuple[int, ...], ...]
    stamina_per_level: PositiveInt

    def validate_shape(self, rows: tuple[tuple[Terrain, ...], ...]) -> None:
        if tuple(map(len, self.elevations)) != tuple(map(len, rows)):
            raise ValueError("elevation dimensions must match terrain rows")
