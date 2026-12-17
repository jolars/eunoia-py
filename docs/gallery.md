---
file_format: mystnb
kernelspec:
  name: python3
---

# A gallery of Euler and Venn diagrams

This page is a gallery of Euler and Venn diagrams and a showcase of the
customization options available through {meth}`~eunoia.EulerFit.plot`. It is the
Python counterpart to the [eulerr
gallery](https://jolars.github.io/eulerr/articles/gallery.html).

```{code-cell} python
import matplotlib.pyplot as plt

import eunoia as eu
```

## Euler diagrams

### Uniform intersections

Here we use squares instead of the default circles.

```{code-cell} python
fit = eu.euler(
    {
        "A": 10,
        "B": 10,
        "C": 10,
        "A&B": 4,
        "A&C": 4,
        "B&C": 4,
        "A&B&C": 2,
    },
    shape="square",
)

fit.plot()
```

### Disjoint sets

Rename the sets simply by choosing the dictionary keys. A flat `edges` dict is
applied to every outline.

```{code-cell} python
fit = eu.euler({"Tom": 1, "Greg": 1, "Alberta": 1})

fit.plot(edges={"linestyle": "--"})
```

To style each outline independently, pass `edges` as a dict keyed by set name
(each value a dict of `PathPatch` kwargs) or as a sequence of such dicts, one
per set in shape order, mirroring how `colors` accepts a per-set dict.

```{code-cell} python
fit = eu.euler({"Tom": 1, "Greg": 1, "Alberta": 1})

fit.plot(
    edges={
        "Tom": {"linestyle": "--", "linewidth": 2},
        "Greg": {"linestyle": ":"},
    },
)
```

### Exterior set names and straight leaders

Set names can hug the outside of their own shapes without leaders. By default,
region blocks that do not fit move outside with straight leaders. Set
`placement` to `"elbow"` for bent leaders or `"interior"` to omit blocks
that do not fit.

```{code-cell} python
fit = eu.euler({"Alpha": 12, "Beta": 10, "Gamma": 8, "Alpha&Beta": 4,
                "Alpha&Gamma": 3, "Beta&Gamma": 2, "Alpha&Beta&Gamma": 1})
fit.plot(
    quantities=True,
    labels={"set_position": "outside", "placement": "straight"},
)
```

### Unit glyphs and packed members

Unit glyphs encode exact integer frequencies as equal-sized dots. By default,
`"coverage"` spreads the dots across each region with a seeded scatter.
Membership input can show who belongs to each region by packing each retained
name at a shared, automatically reduced font scale.

```{code-cell} python
fit = eu.euler({"A": ["Ada", "Grace", "Barbara"],
                "B": ["Grace", "Alan", "Edsger"]})

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
fit.plot(ax=left, glyphs=True, quantities=False)
fit.plot(
    ax=right,
    members={"mode": "packed", "target_aspect_ratio": 1.0},
    quantities=False,
)
fig
```

Both `.plot()` and `.plot_plotly()` accept `obstacle_policy="strict"` in the
`glyphs` or packed `members` dict. Strict mode requires clearance from label
boxes and warns about glyphs or names that cannot fit. Automatic sizing retains
its size floors, so a crowded region can still omit items. The default policy,
`"best_effort"`, allows overlap when necessary to place more items.

```python
fit.plot(glyphs={"obstacle_policy": "strict"})
fit.plot_plotly(members={"mode": "packed", "obstacle_policy": "strict"})
```

For packed names, `target_aspect_ratio=1.0` favors a roughly square block of
rows; larger values favor wider blocks. This preference preserves the selected
font scale and the number of names that fit. It applies to the uniform
arrangement in either backend. Leave it unset to retain the original row packing.

Glyphs also accept `arrangement="rectangular"` for an aligned grid or
`arrangement="low_discrepancy"` for an even scatter without a lattice. Both
ignore the seed and give deterministic results. Packed names accept the same
arrangements: rectangular uses uniform rows, and low-discrepancy placement
scatters the individual names. Packed names default to `"uniform"` rows.

```{code-cell} python
glyph_fit = eu.euler({"A": 24, "B": 20, "A&B": 12}, shape="square")
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
for ax, arrangement in zip(axes, ["rectangular", "low_discrepancy"], strict=True):
    glyph_fit.plot(
        ax=ax,
        glyphs={"arrangement": arrangement},
        labels=False,
        quantities=False,
    )
    ax.set_title(arrangement.replace("_", " "))
fig
```

Set `boundary_gap` to control glyph clearance from region boundaries, holes,
and label boxes separately from `gap`, which controls spacing between glyphs.
For example, `glyphs={"gap": 0.1, "boundary_gap": 1.0}` leaves more space near
region edges while allowing dots to sit closer to one another. Both gaps are
fractions of the glyph radius; centers stay at least
`radius * (1 + boundary_gap)` from region boundaries. Strict obstacle handling
requires the same clearance from label boxes. With automatic coverage sizing,
an unset `boundary_gap` lets the layout leave extra clearance where there is
room. Other layouts and explicit radii use `gap` when `boundary_gap` is unset.

### A set contained in the intersection of two sets

```{code-cell} python
fit = eu.euler(
    {
        "A": 15,
        "B": 15,
        "C": 0,
        "A&B": 3,
        "A&C": 0,
        "B&C": 0,
        "A&B&C": 3,
    }
)
fit.plot(
    colors=["black", "cyan", "orange"],
    edges={"edgecolor": "white", "linewidth": 2},
)
```

### Two sets intersecting inside a third

Per-region `fills` give A alone a neutral gray, the two inner regions blue and
red, and their overlap purple.

```{code-cell} python
fit = eu.euler(
    {
        "A": 15,
        "B": 0,
        "C": 0,
        "A&B": 3,
        "A&C": 3,
        "B&C": 0,
        "A&B&C": 2,
    }
)

fit.plot(
    fills={
        "A": {"facecolor": "lightgray"},
        "A&B": {"facecolor": "cornflowerblue"},
        "A&C": {"facecolor": "lightcoral"},
        "A&B&C": {"facecolor": "mediumpurple"},
    },
)
```

### Difficult set (for circles!)

This relationship cannot be drawn exactly with circles but works well with
ellipses.

```{code-cell} python
fit = eu.euler(
    {"A": 7, "B": 6, "C": 0, "A&B": 0, "A&C": 1, "B&C": 1, "A&B&C": 2},
    shape="ellipse",
)
fit.plot(quantities=True)
```

### Russian doll

Sets intersecting inside other sets.

```{code-cell} python
fit = eu.euler(
    {
        "A": 15,
        "B": 0,
        "C": 0,
        "A&B": 10,
        "A&C": 0,
        "B&C": 0,
        "A&B&C": 5,
    }
)
fit.plot()
```

### Wilkinson set relationship

This set relationship is taken from Wilkinson et al. It works best with
ellipses. We show the *fitted* values rather than the requested ones.

```{code-cell} python
fit = eu.euler(
    {
        "A": 4,
        "B": 6,
        "C": 3,
        "D": 2,
        "E": 7,
        "F": 3,
        "A&B": 2,
        "A&F": 2,
        "B&C": 2,
        "B&D": 1,
        "B&F": 2,
        "C&D": 1,
        "D&E": 1,
        "E&F": 1,
        "A&B&F": 1,
        "B&C&D": 1,
    },
    shape="ellipse",
)
fit.plot(quantities="fitted", edges={"linestyle": ":"})
```

### Gene set

```{code-cell} python
fit = eu.euler(
    {
        "SE": 13,
        "Treat": 28,
        "Anti-CCP": 101,
        "DAS28": 91,
        "SE&Treat": 1,
        "SE&DAS28": 14,
        "Treat&Anti-CCP": 6,
        "SE&Anti-CCP&DAS28": 1,
    }
)
fit.plot(quantities=True)
```

### Three sets intersecting inside a fourth

```{code-cell} python
fit = eu.euler(
    {
        "A": 30,
        "A&B": 3,
        "A&C": 3,
        "A&D": 3,
        "A&B&C": 0.4,
        "A&B&D": 0.4,
        "A&C&D": 0.4,
        "A&B&C&D": 1,
    }
)
fit.plot()
```

### eulerAPE combination

A combination taken from the eulerAPE article, fit with ellipses.

```{code-cell} python
fit = eu.euler(
    {
        "a": 3491,
        "b": 3409,
        "c": 3503,
        "a&b": 120,
        "a&c": 114,
        "b&c": 132,
        "a&b&c": 126,
    },
    shape="ellipse",
)
fit.plot()
```

### Four uniform interactions

This time we fit the diagram using rectangles.

```{code-cell} python
fit = eu.euler(
    {
        "Frodo": 10,
        "Sam": 10,
        "Merry": 10,
        "Pippin": 10,
        "Frodo&Sam": 3,
        "Frodo&Merry": 3,
        "Frodo&Pippin": 0,
        "Sam&Merry": 0,
        "Sam&Pippin": 3,
        "Merry&Pippin": 3,
        "Frodo&Sam&Merry": 1,
        "Frodo&Sam&Pippin": 1,
        "Frodo&Merry&Pippin": 1,
        "Sam&Merry&Pippin": 1,
        "Frodo&Sam&Merry&Pippin": 1,
    },
    shape="rectangle",
)
fit.plot()
```

### Two circles intersecting completely

```{code-cell}
fit = eu.euler({"A": 0, "B": 0, "A&B": 10})
fit.plot();
```

## Styling and the complement

### A universe (complement) box

Pass `complement=` to {func}`~eunoia.euler` to reserve area outside every set;
it comes back as a container that {meth}`~eunoia.EulerFit.plot` draws behind
everything. The `complement=` plot keyword styles that box.

```{code-cell} python
fit = eu.euler({"A": 10, "B": 8, "A&B": 4}, complement=20)
fit.plot(complement={"facecolor": "#eeeeee"}, quantities=True)
```

The complement is labeled `20`. With `quantities="percent"`, each region's
percentage uses the full universe of `42`, including the complement. Fitted
percentages use the fitted container's area instead. Both rendering backends
follow this rule, including when the input values are inclusive set totals.

### Colors as a sequence or a mapping

`colors` accepts either a sequence (one per set, in fit order) or a mapping from
set name to color.

```{code-cell} python
fit = eu.euler({"A": 10, "B": 7, "C": 8, "A&B": 3, "A&C": 4, "B&C": 2, "A&B&C": 1})
fit.plot(colors={"A": "#e41a1c", "B": "#377eb8", "C": "#4daf4a"})
```

### A legend instead of inline labels

Inline labels that don't fit their region are placed outside the diagram with a
leader line, but for very dense diagrams a legend can still be cleaner. Passing
`legend=True` moves the set names into a color-keyed legend and turns the inline
labels off by default (pass `labels=True` to keep both). A dict is forwarded to
matplotlib's `Axes.legend`, so you can control placement and title.

```{code-cell} python
fit = eu.euler({"A": 10, "B": 7, "C": 8, "A&B": 3, "A&C": 4, "B&C": 2, "A&B&C": 1})

fit.plot(legend={"loc": "upper right", "title": "Sets"})
```

### Custom label text and style

`labels` can be a dict for per-set control. Map a set name to a replacement
string (matplotlib
[mathtext](https://matplotlib.org/stable/users/explain/text/mathtext.html)
works, which is part of why we picked matplotlib), to an `Axes.text` kwargs dict
(with an optional `"text"` key for custom text), or to `None`/`False` to hide
that set's label. A dict whose keys are *not* set names (e.g.
`{"fontsize": 14}`) is a uniform style applied to every label instead.

```{code-cell} python
fit = eu.euler({"alpha": 10, "beta": 7, "alpha&beta": 3})
fit.plot(
    labels={
        "alpha": {"text": r"$\alpha$", "fontsize": 22},
        "beta": {"text": r"$\beta$", "fontsize": 22, "color": "crimson"},
    },
)
```

### Original versus fitted quantities

Drawing into axes we create ourselves lets us place two diagrams side by side to
compare the requested values against what the layout achieved.

```{code-cell} python
fit = eu.euler(
    {"A": 7, "B": 6, "A&C": 1, "B&C": 1, "A&B&C": 2, "C": 0},
    shape="ellipse",
)

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))

fit.plot(ax=left, quantities="original")
left.set_title("original")

fit.plot(ax=right, quantities="fitted")
right.set_title("fitted")

fig
```

### Counts and percentages

`quantities` also chooses *how* to display each region. A string picks the
display type—`"counts"` (the raw value, the default) or `"percent"` (the
region's share of the total)—while a dict combines a type, a value source, and
text styling. Passing both types stacks the count above its percentage.

```{code-cell} python
fit = eu.euler(
    {
        "SE": 13,
        "Treat": 28,
        "Anti-CCP": 101,
        "DAS28": 91,
        "SE&Treat": 1,
        "SE&DAS28": 14,
        "Treat&Anti-CCP": 6,
        "SE&Anti-CCP&DAS28": 1,
    }
)

fit.plot(quantities={"type": ["counts", "percent"], "fontsize": 8})
```

## Venn diagrams

{func}`~eunoia.venn` draws topological (non-proportional) Venn diagrams. It
accepts an integer count, a list of names, or a mapping. The default shape is
the ellipse, which supports one through five sets.

Circle, square, and rectangle Venn diagrams support one through three sets;
rotated rectangles support four, and ellipses support up to five.

### Two and three sets

```{code-cell} python
fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))

eu.venn(2).plot(ax=left)
eu.venn(["A", "B", "C"]).plot(ax=right)

fig
```

### Four and five sets

```{code-cell} python
fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))

eu.venn(4).plot(ax=left)
eu.venn(5).plot(ax=right)

fig
```

### Squares and rectangles

Square and rectangle Venn diagrams support up to three sets.

```{code-cell} python
fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))

eu.venn(3, shape="square").plot(ax=left)
eu.venn(3, shape="rectangle").plot(ax=right)

fig
```

### Rotated rectangles

Rotated rectangles support up to four sets. The four-set layout tilts the
rectangles so that all 15 regions open up, the rectangular analogue of the
classic four-ellipse Venn diagram.

```{code-cell} python
fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))

eu.venn(3, shape="rotated_rectangle").plot(ax=left)
eu.venn(4, shape="rotated_rectangle").plot(ax=right)

fig
```

### With region quantities

`venn` accepts the same value mapping as `euler`. The layout stays topological,
but the values are kept as `original_values` and `plot()` labels each region
automatically (pass `quantities=False` to suppress them). This is the usual
"Venn diagram with subset sizes" plot.

```{code-cell} python
eu.venn(
    {
        "A": 12,
        "B": 9,
        "C": 7,
        "A&B": 4,
        "A&C": 3,
        "B&C": 2,
        "A&B&C": 1,
    }
).plot()
```

Use `input="inclusive"` when the values are total set sizes (overlaps included)
rather than per-region counts.

### From membership lists

`venn` accepts the same membership-list input as `euler`; it counts each element
into its region, so the quantities are shown just as above.

```{code-cell} python
eu.venn({"A": ["x", "y", "z"], "B": ["y", "z", "w"], "C": ["z", "w", "q"]}).plot()
```
