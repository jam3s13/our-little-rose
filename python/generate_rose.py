"""Genera una nube de puntos 3D de una rosa y la exporta a JSON."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "rose-particles.json"
rng = np.random.default_rng(23)
positions: list[list[float]] = []
colors: list[list[float]] = []
sizes: list[float] = []
reveal: list[float] = []


def add_point(x: float, y: float, z: float, color: tuple[float, float, float], size: float, progress: float) -> None:
    """Añade una partícula y sus atributos al conjunto exportable."""
    positions.append([round(float(x), 4), round(float(y), 4), round(float(z), 4)])
    colors.append([round(float(c), 4) for c in color])
    sizes.append(float(size))
    reveal.append(float(np.clip(progress, 0.0, 1.0)))


def make_petals() -> None:
    """Construye pétalos superpuestos usando coordenadas polares."""
    layers = [(9, 0.08, 0.92, 0.46), (11, 0.20, 1.05, 0.39), (13, 0.31, 1.16, 0.33)]
    for layer_index, (count, base_radius, length, half_width) in enumerate(layers):
        for petal_index in range(count):
            angle0 = 2 * np.pi * petal_index / count + layer_index * 0.19
            samples = 620
            u = rng.random(samples) ** 0.72
            v = rng.uniform(-1.0, 1.0, samples)
            radial = base_radius + length * u
            width_factor = np.sin(np.pi * np.clip(u, 0.0, 1.0)) ** 0.72
            angle = angle0 + v * half_width * width_factor
            radius = radial + 0.035 * np.sin(5 * angle + layer_index)
            x = radius * np.cos(angle)
            z = radius * np.sin(angle)
            # Curvatura: los bordes se elevan y la punta cae suavemente.
            y = 2.25 + 0.20 * np.sin(np.pi * u) + 0.13 * u**2 + 0.13 * v**2
            y += 0.035 * np.sin(angle * 3 + u * 8)
            shade = rng.uniform(-0.07, 0.07, samples)
            base = np.array([0.95, 0.055, 0.34]) if layer_index < 2 else np.array([1.0, 0.12, 0.43])
            rgb = np.clip(base + shade[:, None] * np.array([1.0, 0.55, 0.8]), 0.0, 1.0)
            for k in range(samples):
                progress = 0.12 + 0.64 * (u[k] * 0.65 + layer_index * 0.12) + rng.uniform(0, 0.12)
                add_point(x[k], y[k], z[k], tuple(rgb[k]), rng.uniform(0.025, 0.052), progress)


def make_center() -> None:
    """Crea el núcleo luminoso con partículas doradas y rosadas."""
    n = 1900
    radius = 0.27 * np.sqrt(rng.random(n))
    angle = rng.uniform(0, 2 * np.pi, n)
    x, z = radius * np.cos(angle), radius * np.sin(angle)
    y = 2.34 + rng.normal(0, 0.045, n) + 0.08 * (radius / 0.27)
    for i in range(n):
        t = rng.random()
        color = (1.0, 0.78 + 0.18 * t, 0.55 + 0.35 * t) if t > 0.42 else (1.0, 0.18, 0.48)
        add_point(x[i], y[i], z[i], color, rng.uniform(0.025, 0.065), rng.uniform(0.56, 0.84))




def make_stem_and_leaves():
    """Genera el tallo y dos hojas con superficie y nervaduras."""

    # =========================================
    # 1. GENERAR EL TALLO
    # =========================================

    n = 2300

    t = rng.random(n)
    angle = rng.uniform(0, 2 * np.pi, n)
    radius = rng.uniform(0.012, 0.045, n)

    x = 0.08 * np.sin(t * 3.2) + radius * np.cos(angle)
    z = radius * np.sin(angle)
    y = 2.18 - 4.35 * t

    for i in range(n):
        add_point(
            x[i],
            y[i],
            z[i],
            (0.08, rng.uniform(0.62, 0.95), 0.28),
            0.025,
            0.68 + 0.25 * t[i]
        )

    # =========================================
    # 2. PUNTO DE NACIMIENTO DE LAS HOJAS
    # =========================================

    attachment_y = 0.72

    # Posición central del tallo a esa altura
    stem_t = (2.18 - attachment_y) / 4.35

    attachment_x = 0.08 * np.sin(stem_t * 3.2)
    attachment_z = 0.0

    # =========================================
    # 3. GENERAR LAS DOS HOJAS
    # =========================================

    for side in (-1, 1):

        length = 1.12

        # -------------------------------------
        # A. SUPERFICIE DE LA HOJA
        # -------------------------------------

        m = 1250

        u = rng.uniform(0.015, 0.99, m)
        v = rng.uniform(-1.0, 1.0, m)

        # El ancho aumenta en el centro y
        # disminuye hacia los extremos.
        width = 0.26 * np.sin(np.pi * u) ** 0.85

        # Posición horizontal
        leaf_x = attachment_x + side * length * u

        # Curvatura vertical
        center_y = attachment_y - 0.34 * u

        leaf_y = (
            center_y
            + width * v
            + 0.10 * np.sin(np.pi * u) * (1 - v**2)
        )

        # Curvatura de profundidad
        leaf_z = (
            attachment_z
            + 0.10 * np.sin(np.pi * u) * (1 - v**2)
        )

        # Color variable según la posición
        for i in range(m):

            center_factor = 1.0 - abs(v[i])

            green = 0.48 + 0.30 * center_factor

            color = (
                0.035,
                green,
                0.16 + 0.06 * center_factor
            )

            add_point(
                leaf_x[i],
                leaf_y[i],
                leaf_z[i],
                color,
                rng.uniform(0.022, 0.032),
                0.78 + 0.16 * u[i]
            )

        # -------------------------------------
        # B. NERVADURA CENTRAL
        # -------------------------------------

        vein_samples = 120

        vein_u = np.linspace(0.02, 0.99, vein_samples)

        for u_value in vein_u:

            x_vein = attachment_x + side * length * u_value

            y_vein = attachment_y - 0.34 * u_value

            z_vein = (
                attachment_z
                + 0.10 * np.sin(np.pi * u_value)
                + 0.015
            )

            add_point(
                x_vein,
                y_vein,
                z_vein,
                (0.12, 0.95, 0.32),
                0.035,
                0.82 + 0.12 * u_value
            )

        # -------------------------------------
        # C. NERVADURAS SECUNDARIAS
        # -------------------------------------

        for vein_number in range(8):

            u_start = 0.16 + vein_number * 0.095

            # Dirección superior e inferior
            for direction in (-1, 1):

                vein_length = 9

                for j in range(vein_length):

                    q = j / (vein_length - 1)

                    u_value = u_start + 0.045 * q

                    v_value = direction * 0.75 * q

                    local_width = (
                        0.26
                        * np.sin(np.pi * u_value) ** 0.85
                    )

                    x_vein = (
                        attachment_x
                        + side * length * u_value
                    )

                    y_vein = (
                        attachment_y
                        - 0.34 * u_value
                        + local_width * v_value
                        + 0.10 * np.sin(np.pi * u_value)
                        * (1 - v_value**2)
                    )

                    z_vein = (
                        attachment_z
                        + 0.10 * np.sin(np.pi * u_value)
                        * (1 - v_value**2)
                        + 0.012
                    )

                    add_point(
                        x_vein,
                        y_vein,
                        z_vein,
                        (0.08, 0.76, 0.24),
                        0.019,
                        0.84 + 0.10 * u_value
                    )



def make_ambient_stars() -> None:
    """Añade estrellas discretas alrededor de la rosa."""
    for _ in range(260):
        x = rng.uniform(-3.0, 3.0)
        y = rng.uniform(-2.2, 3.8)
        z = rng.uniform(-1.8, 1.8)
        add_point(x, y, z, (0.65, 0.72, 1.0), rng.uniform(0.012, 0.026), rng.uniform(0.0, 0.3))


def main() -> None:
    make_petals()
    make_center()
    make_stem_and_leaves()
    make_ambient_stars()
    payload = {"positions": positions, "colors": colors, "sizes": sizes, "reveal": reveal}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"OK: {len(positions):,} partículas guardadas en {OUTPUT}")


if __name__ == "__main__":
    main()
