"""Data classes returned by `eunoia.euler`."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Generic, TypeVar

if TYPE_CHECKING:
    import plotly.graph_objects as go
    from matplotlib.axes import Axes


@dataclass(frozen=True)
class Point:
    """A 2D point."""

    x: float
    y: float


@dataclass(frozen=True)
class Circle:
    """A fitted circle for one input set."""

    set: str
    center: Point
    radius: float


@dataclass(frozen=True)
class Ellipse:
    """A fitted ellipse for one input set."""

    set: str
    center: Point
    semi_major: float
    semi_minor: float
    rotation: float


@dataclass(frozen=True)
class Square:
    """A fitted axis-aligned square for one input set."""

    set: str
    center: Point
    side: float


@dataclass(frozen=True)
class Rectangle:
    """A fitted axis-aligned rectangle for one input set."""

    set: str
    center: Point
    width: float
    height: float


@dataclass(frozen=True)
class RotatedRectangle:
    """A fitted rotated rectangle for one input set.

    ``width`` and ``height`` are the side lengths before rotation; ``rotation``
    is the counterclockwise angle from the x-axis, in radians.
    """

    set: str
    center: Point
    width: float
    height: float
    rotation: float


@dataclass(frozen=True)
class Container:
    """The fitted universe box drawn around a diagram fit with ``complement``.

    The container's area minus the (clipped) union of the shapes equals the
    requested complement area. The leftover region inside the container but
    outside every set is the *complement region*, keyed under the empty
    string in the plot data.
    """

    center: Point
    width: float
    height: float


S = TypeVar("S", Circle, Ellipse, Square, Rectangle, RotatedRectangle)


def _shape_kind_label(class_name: str) -> str:
    """Space-separated lowercase shape name for ``repr`` (``RotatedRectangle``
    -> ``"rotated rectangle"``)."""
    return " ".join(w.lower() for w in re.findall(r"[A-Z][a-z]*", class_name))


@dataclass(frozen=True, repr=False)
class EulerFit(Generic[S]):
    """Result of fitting an area-proportional Euler diagram.

    Attributes
    ----------
    shapes:
        Tuple of fitted shapes (one per input set), in the order the sets
        were first encountered in the input.
    original_values:
        The values originally passed in. Keys are canonical (sorted) form.
    fitted_values:
        The fitted areas, expressed in the same scale as ``original_values``
        (exclusive or inclusive, depending on ``input``).
    residuals:
        ``original_values - fitted_values`` per region.
    region_error:
        Per-region error (eunoia core's region_error metric, always in
        per-region exclusive form).
    diag_error:
        Maximum region error (eulerAPE-style worst-case metric).
    stress:
        venneuler-style stress metric.
    loss:
        Final value of the objective the optimizer minimized.
    container:
        The fitted universe box, when the diagram was fit with
        ``complement``; otherwise ``None``.
    members:
        For membership-list input, or array/DataFrame input with ``ids=``, a
        mapping from canonical region key to the sorted member names in that
        region; ``None`` for area/int input that carries no identities. Enables
        ``plot(members=True)``.
    """

    shapes: tuple[S, ...]
    original_values: dict[str, float]
    fitted_values: dict[str, float]
    residuals: dict[str, float]
    region_error: dict[str, float]
    diag_error: float
    stress: float
    loss: float
    container: Container | None = None
    members: dict[str, list[str]] | None = field(default=None, repr=False)
    plot_data: dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    def __repr__(self) -> str:
        shape_kind = (
            _shape_kind_label(type(self.shapes[0]).__name__) + "s"
            if self.shapes
            else "shapes"
        )
        n = len(self.shapes)
        header = (
            f"EulerFit ({n} {shape_kind}, "
            f"diag_error={self.diag_error:.4g}, "
            f"stress={self.stress:.4g}, "
            f"loss={self.loss:.4g})\n"
        )
        region_labels = list(self.original_values)
        if not region_labels:
            return header.rstrip()
        label_w = max(len(k) for k in region_labels)
        col_w = 12
        cols = ("original", "fitted", "residual", "regionError")
        head_row = "  " + " " * label_w + "".join(c.rjust(col_w) for c in cols) + "\n"
        body = ""
        for k in region_labels:
            body += "  " + k.ljust(label_w)
            body += f"{self.original_values[k]:>{col_w}.4g}"
            body += f"{self.fitted_values[k]:>{col_w}.4g}"
            body += f"{self.residuals[k]:>{col_w}.4g}"
            body += f"{self.region_error.get(k, 0.0):>{col_w}.4g}"
            body += "\n"
        return header + head_row + body.rstrip("\n")

    def plot(
        self,
        *,
        ax: Axes | None = None,
        colors: Sequence[Any] | dict[str, Any] | None = None,
        fills: dict[str, dict[str, Any]] | None = None,
        edges: dict[str, Any] | Sequence[dict[str, Any]] | None = None,
        labels: bool | dict[str, Any] | None = None,
        quantities: bool | str | dict[str, Any] | None = None,
        members: bool | dict[str, Any] | None = None,
        glyphs: bool | dict[str, Any] = False,
        legend: bool | dict[str, Any] = False,
        complement: dict[str, Any] | None = None,
    ) -> Axes:
        """Render the fitted diagram with matplotlib.

        Parameters
        ----------
        ax:
            Existing matplotlib Axes to draw into. If ``None``, a new figure
            and axes are created via ``plt.subplots()``.
        colors:
            Per-set colors. Either a sequence of colors (one per set, in
            shape order) or a dict mapping set name to color. ``None`` uses
            the ``palette`` global option (matplotlib's ``tab10`` by default;
            see :func:`eunoia.options`).
        fills:
            Per-region fill style overrides. Maps canonical region key to a
            dict of ``PathPatch`` keyword arguments.
        edges:
            Edge (set boundary) style overrides, as ``PathPatch`` keyword
            arguments. A flat dict is applied uniformly to every set outline;
            a dict keyed by set name (with kwargs dicts as values) styles each
            set independently (sets absent from the dict are left at their
            defaults); a sequence of kwargs dicts assigns one style per set in
            shape order.
        labels:
            Set name labels at each set's anchor. ``None`` (default) shows
            them when there is no legend and hides them when a legend is drawn;
            ``True`` or ``False`` force them on or off. A dict turns labels on
            and customizes text and style: either a **per-set** mapping (keys are
            set names) whose values are a replacement string, an ``ax.text``
            kwargs dict (with an optional ``"text"`` key for custom text such
            as mathtext ``r"$\alpha$"``), or ``None`` or ``False`` to hide that
            set; or a **uniform** ``ax.text`` kwargs dict (no key a set name)
            applied to every label, e.g. ``{"fontsize": 14}``.
            Three reserved keys control placement rather than text style:
            ``set_position`` is ``"inside"`` (default) or ``"outside"``;
            ``set_placement`` configures exterior set names with ``margin``,
            ``angular_steps``, and ``precision``. For region blocks that
            cannot fit, ``placement`` accepts ``"straight"`` (default) for
            straight leaders, ``"elbow"`` for bent leaders, or ``"interior"``
            to omit those blocks. A dict accepts ``strategy``, ``margin``,
            ``min_gap`` (elbow only), ``precision``, ``tether``,
            ``leader_gap``, and ``leader`` (line styling).
            The legacy strategies ``"raycast"``, ``"force_directed"``, and
            ``"matched"`` remain available. ``iterations`` tunes only
            ``"force_directed"``.
        quantities:
            Show per-region values. ``None`` (default) shows nothing for an
            :class:`EulerFit`; for a :class:`VennFit` it shows the supplied
            values when the diagram was built with quantities, and nothing
            otherwise. ``False`` always shows nothing; ``True`` shows the input
            values as raw counts. A string selects
            either the value *source* (``"original"``, the input values, the
            default; or ``"fitted"``, the fitted areas) or the display *type*
            (``"counts"``, raw values; or ``"percent"``, each region's share
            of the total). A dict combines both and adds text styling:
            ``{"source": "fitted", "type": ["counts", "percent"],
            "color": "dimgray", "fontsize": 8}``. ``type`` may name both
            ``"counts"`` and ``"percent"`` to stack the count above the
            percentage; any other keys are forwarded to ``ax.text``.
            With a complement, its quantity is included. Percentages use the
            whole universe: the exclusive input total including the complement
            for ``"original"``, or the container's area for ``"fitted"``.
            Inclusive input values retain their original scale.
        members:
            Show each region's member names (available only when the fit carries
            :attr:`members`, i.e. membership-list input, or array/DataFrame input
            with ``ids=``; requesting them otherwise raises). ``None`` (default)
            or ``False`` shows nothing; ``True`` lists every member. A dict adds
            options and text styling: ``max`` caps how many names are listed per
            region, replacing the rest with a ``"+N more"`` line, and any other
            keys are forwarded to ``ax.text`` (e.g. ``color``, ``fontsize``).
            By default, long member lists that do not fit inside a region move
            outside with a straight leader. Use ``max`` to keep blocks compact. Set
            ``mode="packed"`` in the dict to pack each name individually
            inside its region. Packed mode also accepts ``arrangement``,
            ``scale``, ``min_scale``, ``gap``, ``seed``, ``precision``, and
            ``max_attempts``. Set ``obstacle_policy="strict"`` to require
            clearance from label boxes. The default, ``"best_effort"``, allows
            overlap when names cannot fit while clearing the labels. Strict
            mode retains the font scale floors and warns about omitted names.
            ``target_aspect_ratio`` balances uniform rows toward a preferred
            width-to-height ratio (e.g. ``1.0`` for a roughly square block).
            This preference preserves the selected font scale and placed
            count. ``None`` (default) keeps the original row packing.
            ``arrangement`` defaults to ``"uniform"`` rows. ``"rectangular"``
            and ``"coverage"`` also use row packing. ``"low_discrepancy"``
            scatters names deterministically, and ``"random"`` uses a seeded
            scatter.
        glyphs:
            Draw one equal-sized dot per requested exclusive unit. ``False``
            (default) disables glyphs. ``True`` uses automatic sizing and
            ``arrangement="coverage"``, a seeded scatter that spreads dots
            across each region. Automatic coverage sizing caps the dot
            diameter at 5% of the diagram's longest span. Set ``radius`` in
            diagram units to use a fixed size. A dict accepts
            ``arrangement`` (``"coverage"``, ``"uniform"`` for a hexagonal
            lattice, ``"rectangular"`` for aligned rows and columns,
            ``"low_discrepancy"`` for a deterministic scatter, or ``"random"``
            for a seeded scatter), ``radius``, ``gap``,
            ``boundary_gap``, ``seed``, ``precision``, and ``max_attempts``, plus
            circle style overrides.
            Dots use the region fill tinted 55% toward white by default.
            Outlines use dark gray or white based on the region's contrast
            over white. Use ``tint`` to adjust the fill, ``edge_tint`` to tint
            the outline from the region color, or ``facecolor`` and
            ``edgecolor`` to set the colors directly.
            Quantities must be finite, nonnegative integers; they are never
            rounded silently.
            ``obstacle_policy="strict"`` requires clearance from label boxes
            and warns about unplaced glyphs, including with automatic sizing.
            The default, ``"best_effort"``, allows overlap when necessary.
            ``gap`` controls spacing between glyphs as a fraction of their
            radius. ``boundary_gap`` separately controls clearance from region
            boundaries, holes, and label boxes. ``None`` (default) lets
            coverage with automatic sizing increase clearance where the dots
            still fit. Other layouts and explicit radii use ``gap`` when
            ``boundary_gap`` is unset. Glyph centers stay at least
            ``radius * (1 + boundary_gap)``
            from region boundaries, and strict mode requires the same
            clearance from label boxes.
        legend:
            Draw a legend mapping each set to a color swatch, useful when
            in-diagram labels overlap. ``True`` uses matplotlib defaults; a
            dict is forwarded to ``ax.legend()`` (e.g. ``loc``, ``title``,
            ``ncol``, ``bbox_to_anchor``). When set, ``labels`` defaults off.
        complement:
            Style overrides (``Rectangle`` patch kwargs) for the universe
            container box, drawn only when the fit has a ``container``.
            Ignored otherwise.

        Returns
        -------
        matplotlib.axes.Axes
            The axes the diagram was drawn into.
        """
        from eunoia._plot import render

        return render(
            self,
            ax=ax,
            colors=colors,
            fills=fills,
            edges=edges,
            labels=labels,
            quantities=quantities,
            members=members,
            glyphs=glyphs,
            legend=legend,
            complement=complement,
        )

    def plot_plotly(
        self,
        *,
        width: int = 700,
        height: int | None = None,
        colors: Sequence[Any] | dict[str, Any] | None = None,
        fills: dict[str, dict[str, Any]] | None = None,
        edges: dict[str, Any] | Sequence[dict[str, Any]] | None = None,
        labels: bool | dict[str, Any] | None = None,
        quantities: bool | str | dict[str, Any] | None = None,
        members: bool | dict[str, Any] | None = None,
        glyphs: bool | dict[str, Any] = False,
        legend: bool | dict[str, Any] = False,
        complement: dict[str, Any] | None = None,
        hover: bool | str = True,
        title: str | dict[str, Any] | None = None,
    ) -> go.Figure:
        """Render the fitted diagram to an interactive plotly figure.

        The interactive counterpart to :meth:`plot`, requiring the optional
        ``eunoia[plotly]`` extra (``pip install 'eunoia[plotly]'``). It draws the
        same area-proportional geometry and size-aware labels, but as a
        :class:`plotly.graph_objects.Figure` with per-region hover tooltips --
        useful for dense multi-set diagrams where member names do not fit inside
        small regions.

        Most parameters mirror :meth:`plot` (``colors``, ``fills``, ``edges``,
        ``labels``, ``quantities``, ``members``, ``glyphs``, ``legend``, and
        ``complement``);
        style dicts are read as the analogous plotly properties (the honored
        keys are colors, ``alpha``, ``linewidth``, and ``fontsize``). The
        plotly-only parameters are:

        Parameters
        ----------
        width:
            Figure width in pixels (default 700). The height defaults to
            whatever preserves the diagram's aspect ratio.
        height:
            Figure height in pixels. ``None`` (default) derives it from
            ``width`` and the diagram's aspect ratio.
        hover:
            Per-region hover tooltips. ``True`` (default) shows each region's
            key, its count, and -- when the fit carries :attr:`members` -- its
            member names; ``"members"`` or ``"quantities"`` restrict the
            tooltip to one of those; ``False`` disables hover.
        title:
            Figure title, drawn in a band at the top (like matplotlib's
            ``tight_layout``): with a fixed ``height`` the figure keeps its
            size and the diagram shrinks to make room; without one the band is
            added on top. Lines break only at ``<br>``. A string uses a font
            that scales gently with ``width`` (20 px at 500 px, times
            ``sqrt(width / 500)``) and
            shrinks so the band takes at most a quarter of ``height``; a dict
            such as ``{"text": "...", "fontsize": 20}`` uses that size as-is
            (other keys go to plotly's ``layout.title``). ``None`` (default)
            adds none.

        Returns
        -------
        plotly.graph_objects.Figure
            The interactive figure.
        """
        from eunoia._plotly import render_plotly

        return render_plotly(
            self,
            width=width,
            height=height,
            colors=colors,
            fills=fills,
            edges=edges,
            labels=labels,
            quantities=quantities,
            members=members,
            glyphs=glyphs,
            legend=legend,
            complement=complement,
            hover=hover,
            title=title,
        )


class VennFit(EulerFit[S]):
    """Result of laying out a (non-proportional) Venn diagram.

    Shares :class:`EulerFit`'s structure and ``plot()`` method, but the
    diagram is *topological*: every set intersection is drawn regardless of
    its area, so the area-proportional error metrics are not meaningful and
    are left at zero. ``fitted_values`` holds the geometric area of each
    region; ``original_values`` is empty (a Venn layout has no requested
    areas).
    """

    def __repr__(self) -> str:
        names = [s.set for s in self.shapes]
        kind = (
            _shape_kind_label(type(self.shapes[0]).__name__) if self.shapes else "shape"
        )
        return f"VennFit ({len(names)} sets [{kind}]: {', '.join(names)})"
