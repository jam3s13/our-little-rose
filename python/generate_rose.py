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
    """Genera pétalos individuales con volumen, curvatura y bordes orgánicos."""

    # count, base_radius, length, half_width, height, opening
    layers = [
        # count, radius, length, width, height, opening
        (9,  0.08, 0.82, 0.39,  0.16, 0.30),
        (11, 0.18, 1.02, 0.40,  0.02, 0.58),
        (13, 0.32, 1.14, 0.35, -0.12, 0.88),
    ]

    interior_samples = 528
    edge_samples = 46

    for layer_index, (
        count,
        base_radius,
        length,
        half_width,
        layer_height,
        opening
    ) in enumerate(layers):

        for petal_index in range(count):

            # =====================================
            # A. IDENTIDAD INDIVIDUAL DEL PÉTALO
            # =====================================
            # Desfase angular entre capas para mejorar la superposición.
            angle_step = 2.0 * np.pi / count

            layer_rotation = angle_step * 0.50 * layer_index

            # Variación individual moderada.
            natural_variation = rng.uniform(-0.045, 0.045)

            angle0 = (
                petal_index * angle_step
                + layer_rotation
                + natural_variation
            )

            phase = rng.uniform(0.0, 2.0 * np.pi)
            individual_length = length * rng.uniform(0.94, 1.06)
            individual_width = half_width * rng.uniform(0.94, 1.06)

            # =====================================
            # B. SUPERFICIE PARAMÉTRICA
            # =====================================

            def petal_surface(u, v):

                # Apertura longitudinal del pétalo.
                width_factor = (
                    np.sin(np.pi * u) ** 0.78
                )

                # Anchura transversal.
                lateral = (
                    individual_width
                    * width_factor
                    * v
                )

                # Ondulación natural de los bordes.
                edge_wave = (
                    0.018 * np.sin(2.0 * np.pi * 3.0 * u + phase)
                    + 0.009 * np.sin(2.0 * np.pi * 7.0 * u + phase)
                )

                lateral += (
                    edge_wave
                    * np.abs(v) ** 5
                    * opening
                )

                # Longitud radial.
                radial = (
                    base_radius
                    + individual_length * u
                )

                # Coordenadas horizontales locales.
                local_x = radial
                local_z = lateral

                # Rotación alrededor del centro de la rosa.
                x = (
                    local_x * np.cos(angle0)
                    - local_z * np.sin(angle0)
                )

                z = (
                    local_x * np.sin(angle0)
                    + local_z * np.cos(angle0)
                )

                # =================================
                # C. CURVATURA VERTICAL
                # =================================

                longitudinal_arch = (
                    0.28 * np.sin(np.pi * u)
                )

                central_cup = (
                    0.16
                    * np.sin(np.pi * u)
                    * (1.0 - v**2)
                )

                edge_drop = (
                    0.18
                    * np.sin(np.pi * u)
                    * np.abs(v)**2
                )

                edge_curl = (
                    0.035
                    * np.sin(2.0 * np.pi * u + phase)
                    * np.abs(v)**3
                    * opening
                )

                y = (
                    2.25
                    + layer_height
                    + longitudinal_arch
                    + central_cup
                    - edge_drop
                    + edge_curl
                    + 0.11 * u**2
                )

                # =================================
                # D. CURVATURA DE PROFUNDIDAD
                # =================================

                depth_camber = (
                    0.13
                    * np.sin(np.pi * u)
                    * (1.0 - v**2)
                    - 0.035
                    * np.sin(np.pi * u)
                    * v**2
                )

                depth_wave = (
                    0.025
                    * np.sin(2.0 * np.pi * u + phase)
                    * np.abs(v)**3
                    * opening
                )

                z += depth_camber + depth_wave

                return x, y, z

            # =====================================
            # E. PARTÍCULAS DEL INTERIOR
            # =====================================

            u = rng.random(interior_samples) ** 0.78
            v = rng.uniform(-1.0, 1.0, interior_samples)

            x, y, z = petal_surface(u, v)

            shade = rng.uniform(
                -0.055,
                0.055,
                interior_samples
            )

            base_color = np.array(
                [0.96, 0.055, 0.34]
                if layer_index < 2
                else [1.0, 0.10, 0.40]
            )

            rgb = np.clip(
                base_color
                + shade[:, None] * np.array([1.0, 0.65, 0.85]),
                0.0,
                1.0
            )

            for k in range(interior_samples):

                # Aparición progresiva desde el interior
                # hacia las capas exteriores.
                progress = (
                    0.12
                    + 0.64 * (
                        u[k] * 0.65
                        + layer_index * 0.12
                    )
                    + rng.uniform(0.0, 0.12)
                )

                add_point(
                    x[k],
                    y[k],
                    z[k],
                    tuple(rgb[k]),
                    rng.uniform(0.025, 0.052),
                    progress
                )

            # =====================================
            # F. CONTORNOS DE LOS PÉTALOS
            # =====================================

            edge_u = np.linspace(
                0.025,
                0.975,
                edge_samples
            )

            for edge_side in (-1, 1):

                edge_v = np.full(
                    edge_samples,
                    edge_side * 0.985
                )

                edge_x, edge_y, edge_z = petal_surface(
                    edge_u,
                    edge_v
                )

                for k in range(edge_samples):

                    glow = (
                        0.18
                        + 0.20 * np.sin(np.pi * edge_u[k])
                    )

                    add_point(
                        edge_x[k],
                        edge_y[k],
                        edge_z[k],
                        (
                            1.0,
                            0.18 + glow,
                            0.48 + glow * 0.35
                        ),
                        0.030,
                        0.76 + 0.12 * edge_u[k]
                    )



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



def make_stem_and_leaves() -> None:
    """Genera un tallo curvo y dos hojas con superficie paramétrica 3D."""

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

    # Los anclajes se asignan individualmente dentro del bucle de hojas.
    # side=1: hoja superior; side=-1: hoja inferior.

    # =========================================
    # 3. FUNCIÓN MATEMÁTICA DE LA SUPERFICIE
    # =========================================

    def leaf_surface(u, v, side):
        """
        Calcula la superficie tridimensional de una hoja.

        u: posición longitudinal [0, 1].
        v: posición transversal [-1, 1].
        side: orientación de la hoja (-1 o 1).
        """

        length = 1.12
        max_width = 0.285

        # Anchura variable.
        width = max_width * np.sin(np.pi * u) ** 0.82

        # Dentado orgánico del margen: una onda principal y otra
        # armónica más pequeña para evitar un patrón demasiado uniforme.
        phase = side * 0.45
        serration = (
            0.050 * np.sin(2 * np.pi * 22 * u + phase)
            + 0.012 * np.sin(2 * np.pi * 44 * u + phase * 1.35)
        )

        # El dentado aparece progresivamente solo cerca de los bordes.
        edge_factor = 1.0 + serration * np.abs(v) ** 9
        transverse = width * v * edge_factor

        # Curvatura vertical.
        center_y = attachment_y - 0.34 * u

        arch = (
            0.10
            * np.sin(np.pi * u)
            * (1 - v**2)
        )

        # Curvatura de profundidad.
        camber = (
            0.12 * np.sin(np.pi * u) * (1 - v**2)
            - 0.025 * np.sin(np.pi * u) * v**2
        )

        sweep = 0.035 * np.sin(np.pi * u)

        # Coordenadas locales.
        dx = side * (length * u + sweep)
        dy = center_y - attachment_y + transverse + arch
        dz = camber

        # =====================================
        # ROTACIÓN HORIZONTAL: EJE Y
        # =====================================

        yaw = np.deg2rad(25.0 if side == 1 else 8.0)

        cos_yaw = np.cos(yaw)
        sin_yaw = np.sin(yaw)

        x_rotated = dx * cos_yaw + dz * sin_yaw
        z_rotated = -dx * sin_yaw + dz * cos_yaw

        # =====================================
        # INCLINACIÓN VERTICAL: EJE X
        # =====================================

        pitch = np.deg2rad(7.0 if side == 1 else -4.0)

        cos_pitch = np.cos(pitch)
        sin_pitch = np.sin(pitch)

        y_rotated = dy * cos_pitch - z_rotated * sin_pitch
        z_final = dy * sin_pitch + z_rotated * cos_pitch

        # Coordenadas finales.
        leaf_x = leaf_attachment_x + x_rotated
        leaf_y = attachment_y + y_rotated
        leaf_z = attachment_z + z_final

        return leaf_x, leaf_y, leaf_z

    
    def leaf_surface_offset(u, v, side, offset):
        """
        Desplaza puntos perpendicularmente a la superficie
        utilizando una aproximación numérica del vector normal.
        """

        epsilon = 0.0001

        u = np.asarray(u, dtype=float)
        v = np.asarray(v, dtype=float)

        # Limitar coordenadas para evitar salir de la superficie.
        u_safe = np.clip(u, 0.001, 0.999)
        v_safe = np.clip(v, -0.999, 0.999)

        # Derivada parcial respecto a u.
        pu_plus = np.stack(
            leaf_surface(
                np.clip(u_safe + epsilon, 0.001, 0.999),
                v_safe,
                side
            ),
            axis=-1
        )

        pu_minus = np.stack(
            leaf_surface(
                np.clip(u_safe - epsilon, 0.001, 0.999),
                v_safe,
                side
            ),
            axis=-1
        )

        # Derivada parcial respecto a v.
        pv_plus = np.stack(
            leaf_surface(
                u_safe,
                np.clip(v_safe + epsilon, -0.999, 0.999),
                side
            ),
            axis=-1
        )

        pv_minus = np.stack(
            leaf_surface(
                u_safe,
                np.clip(v_safe - epsilon, -0.999, 0.999),
                side
            ),
            axis=-1
        )

        tangent_u = (pu_plus - pu_minus) / (2 * epsilon)
        tangent_v = (pv_plus - pv_minus) / (2 * epsilon)

        # Producto vectorial: obtiene la normal.
        normal = np.cross(tangent_u, tangent_v)

        magnitude = np.linalg.norm(normal, axis=-1, keepdims=True)

        normal = normal / np.maximum(magnitude, 1e-12)

        # Orientar la normal hacia el semiespacio Z positivo.
        normal = np.where(
            normal[..., 2:3] < 0,
            -normal,
            normal
        )

        # Obtener la superficie original.
        surface = np.stack(
            leaf_surface(u_safe, v_safe, side),
            axis=-1
        )

        # Desplazar perpendicularmente.
        result = surface + normal * offset

        return result[..., 0], result[..., 1], result[..., 2]


    # =========================================
    # 4. GENERAR LAS DOS HOJAS
    # =========================================

    for side in (-1, 1):

        # -------------------------------------
        # 4A. ANCLAJE INDEPENDIENTE POR HOJA
        # -------------------------------------

        attachment_y = 0.88 if side == 1 else 0.48
        stem_t = (2.18 - attachment_y) / 4.35
        attachment_x = 0.08 * np.sin(stem_t * 3.2)
        # Separación longitudinal para hacer visible el nacimiento de la hoja.
        # El desplazamiento conserva la orientación de cada hoja.
        PETIOLE_EXTENSION = 0.12
        leaf_attachment_x = attachment_x + side * PETIOLE_EXTENSION
        attachment_z = 0.0

        # -------------------------------------
        # 4B. PECÍOLO CURVO CON TRANSICIÓN DE GROSOR
        # -------------------------------------

        # El punto inicial queda sobre la superficie aproximada del tallo.
        stem_dx_dt = 0.256 * np.cos(stem_t * 3.2)
        stem_dy_dt = -4.35
        tangent_norm = np.hypot(stem_dx_dt, stem_dy_dt)
        normal_x = -stem_dy_dt / tangent_norm
        normal_y = stem_dx_dt / tangent_norm

        P0 = np.array([
            attachment_x + side * normal_x * 0.034,
            attachment_y + normal_y * 0.034,
            0.012
        ])

        # El pecíolo termina exactamente sobre la superficie
        # desplazada donde comienza la nervadura central.
        P3_values = leaf_surface_offset(
            0.015,
            0.0,
            side,
            0.022
        )

        P3 = np.array([float(value) for value in P3_values])

        
        direction = P3 - P0

        # Puntos de control: curva orgánica con salida visible del tallo.
        P1 = P0 + direction * 0.32
        P1[2] += 0.055

        P2 = P0 + direction * 0.76
        P2[2] += 0.030

        # Mayor continuidad visual en la curva.
        petiole_samples = 110
        petiole_s = np.linspace(0.0, 1.0, petiole_samples)
        one_minus_s = 1.0 - petiole_s

        petiole_curve = (
            one_minus_s[:, None] ** 3 * P0
            + 3 * one_minus_s[:, None] ** 2 * petiole_s[:, None] * P1
            + 3 * one_minus_s[:, None] * petiole_s[:, None] ** 2 * P2
            + petiole_s[:, None] ** 3 * P3
        )

        for j, point in enumerate(petiole_curve):

            s = petiole_s[j]
            smooth_s = s**2 * (3.0 - 2.0 * s)

            # Grosor progresivamente menor hacia la hoja.
            petiole_radius = 0.036 * (1.0 - smooth_s) + 0.018 * smooth_s

            add_point(
                point[0],
                point[1],
                point[2],
                (0.055, 0.80 + 0.10 * smooth_s, 0.22),
                petiole_radius,
                0.74 + 0.10 * s
            )


        # -------------------------------------
        # A. SUPERFICIE DE LA HOJA
        # -------------------------------------

        m = 1600

        u = rng.uniform(0.015, 0.99, m)
        v = rng.uniform(-1.0, 1.0, m)

        leaf_x, leaf_y, leaf_z = leaf_surface(u, v, side)

        for i in range(m):

            center_factor = 1.0 - abs(v[i])

            green = (
                0.43
                + 0.24 * center_factor
                + 0.08 * np.sin(np.pi * u[i])
            )

            color = (
                0.035,
                min(green, 0.85),
                0.15 + 0.07 * center_factor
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
        # A2. CONTORNO DENTADO DE LA HOJA
        # -------------------------------------

        edge_samples = 264
        edge_u = np.linspace(0.015, 0.99, edge_samples)

        for edge_side in (-1, 1):
            # Mantener los puntos ligeramente dentro del dominio
            # para que la estimación de la normal sea estable.
            edge_v = np.full(edge_samples, edge_side * 0.985)

            edge_x, edge_y, edge_z = leaf_surface_offset(
                edge_u, edge_v, side, 0.012
            )

            for i in range(edge_samples):
                edge_glow = 0.72 + 0.16 * np.sin(np.pi * edge_u[i])
                add_point(
                    edge_x[i], edge_y[i], edge_z[i],
                    (0.045, edge_glow, 0.22),
                    0.026,
                    0.82 + 0.12 * edge_u[i]
                )

        # -------------------------------------
        # B. NERVADURA CENTRAL
        # -------------------------------------

        vein_samples = 220
        vein_u = np.linspace(0.015, 0.99, vein_samples)
        vein_v = np.zeros(vein_samples)

        vein_x, vein_y, vein_z = leaf_surface_offset(
            vein_u, vein_v, side, 0.022
        )

        for i in range(vein_samples):
            add_point(
                vein_x[i], vein_y[i], vein_z[i],
                (0.12, 0.98, 0.35),
                0.038,
                0.82 + 0.12 * vein_u[i]
            )

        # -------------------------------------
        # C. NERVADURAS SECUNDARIAS
        # CURVAS CUADRÁTICAS DE BÉZIER
        # -------------------------------------

        for vein_number in range(10):
            u_start = 0.14 + vein_number * 0.078

            for direction in (-1, 1):
                P0 = np.array([u_start, 0.0])
                P1 = np.array([
                    u_start + 0.022,
                    direction * 0.38
                ])
                P2 = np.array([
                    u_start + 0.060,
                    direction * 0.91
                ])

                vein_length = 28
                q = np.linspace(0.0, 1.0, vein_length)
                one_minus_q = 1.0 - q

                curve = (
                    one_minus_q[:, None] ** 2 * P0
                    + 2 * one_minus_q[:, None] * q[:, None] * P1
                    + q[:, None] ** 2 * P2
                )

                u_values = curve[:, 0]
                v_values = curve[:, 1]

                sec_x, sec_y, sec_z = leaf_surface_offset(
                    u_values, v_values, side, 0.016
                )

                for j in range(vein_length):
                    intensity = 0.76 + 0.18 * np.sin(np.pi * q[j])
                    add_point(
                        sec_x[j], sec_y[j], sec_z[j],
                        (0.055, intensity, 0.24),
                        0.024,
                        0.84 + 0.10 * u_values[j]
                    )

                # -------------------------------------
                # D. NERVADURAS TERCIARIAS
                # Ramificaciones cortas que conectan las
                # nervaduras secundarias con el margen.
                # -------------------------------------

                for branch_index, branch_q in enumerate((0.43, 0.68)):
                    branch_start = (
                        (1.0 - branch_q) ** 2 * P0
                        + 2 * (1.0 - branch_q) * branch_q * P1
                        + branch_q ** 2 * P2
                    )

                    branch_end_u = min(branch_start[0] + 0.035, 0.985)
                    branch_end_v = direction * 0.965

                    B0 = branch_start
                    B1 = np.array([
                        branch_start[0] + 0.018,
                        direction * min(abs(branch_start[1]) + 0.22, 0.94)
                    ])
                    B2 = np.array([branch_end_u, branch_end_v])

                    branch_samples = 10
                    r = np.linspace(0.0, 1.0, branch_samples)
                    one_minus_r = 1.0 - r

                    branch_curve = (
                        one_minus_r[:, None] ** 2 * B0
                        + 2 * one_minus_r[:, None] * r[:, None] * B1
                        + r[:, None] ** 2 * B2
                    )

                    branch_u = branch_curve[:, 0]
                    branch_v = branch_curve[:, 1]

                    tri_x, tri_y, tri_z = leaf_surface_offset(
                        branch_u, branch_v, side, 0.013
                    )

                    for k in range(branch_samples):
                        intensity = 0.62 + 0.20 * np.sin(np.pi * r[k])
                        add_point(
                            tri_x[k], tri_y[k], tri_z[k],
                            (0.045, intensity, 0.20),
                            0.018,
                            0.86 + 0.08 * branch_u[k]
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
