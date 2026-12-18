"""Fixtures page for Bombadil (https://github.com/antithesishq/bombadil).

Native is a static export (no Reflex state), so the fixtures are plain DOM
driven by one script run on mount. Stable ``id`` / ``data-*`` hooks let
``bombadil/specification.ts`` extract state and assert properties. Visit
``/bombadil?bug=counter`` (or ``notifications`` / ``form`` / ``leak``) to
switch on a deliberate defect and confirm Bombadil actually finds it.
"""

import reflex as rx

from components.ui.button import button

MAX_NOTIFICATIONS = 5
MAX_COUNTER = 3
LEAK_BATCH = 400

_SCRIPT = f"""
(() => {{
  const MAX_COUNTER = {MAX_COUNTER}, MAX_NOTIFICATIONS = {MAX_NOTIFICATIONS}, LEAK_BATCH = {LEAK_BATCH};
  const bug = new URLSearchParams(location.search).get("bug") || "";
  const known = ["counter", "notifications", "form", "leak"];
  const $ = (q) => document.querySelector(q);
  const state = {{ counter: 0, seq: 0, loading: false }};
  const setText = (q, t) => {{ const e = $(q); if (e) e.textContent = t; }};
  const render = () => setText("#counter-value", String(state.counter));
  const act = {{
    "counter-increment": () => {{ if (state.counter < MAX_COUNTER) state.counter++; render(); }},
    "counter-decrement": () => {{ state.counter = bug === "counter" ? state.counter - 1 : Math.max(0, state.counter - 1); render(); }},
    "counter-reset": () => {{ state.counter = 0; render(); }},
    "notify": () => {{
      const ul = $("#notifications");
      const li = document.createElement("li");
      li.className = "rounded border px-3 py-1 text-sm";
      li.setAttribute("data-notification", "true");
      li.textContent = "Notification " + (++state.seq);
      ul.appendChild(li);
      if (bug !== "notifications") while (ul.children.length > MAX_NOTIFICATIONS) ul.removeChild(ul.firstChild);
    }},
    "dismiss-all": () => {{ $("#notifications").replaceChildren(); }},
    "load-data": () => {{
      if (state.loading) return;
      state.loading = true;
      const box = $("#async-status");
      const make = (id, text) => {{
        const p = document.createElement("p");
        p.id = id; p.className = "text-sm"; p.textContent = text;
        return p;
      }};
      box.replaceChildren(make("loading", "Loading…"));
      setTimeout(() => {{
        if (bug === "leak") {{
          const bin = $("#leak-bin");
          for (let i = 0; i < LEAK_BATCH; i++) bin.appendChild(document.createElement("span"));
        }}
        box.replaceChildren(make("loaded", "Data loaded"));
        state.loading = false;
      }}, 500);
    }},
  }};
  document.addEventListener("click", (ev) => {{
    const el = ev.target.closest("[data-testid]");
    const fn = el && act[el.getAttribute("data-testid")];
    if (fn) fn();
  }});
  document.addEventListener("input", (ev) => {{
    if (ev.target.id === "name-input" && bug !== "form") setText("#name-error", "");
  }});
  document.addEventListener("submit", (ev) => {{
    if (ev.target.id !== "name-form") return;
    ev.preventDefault();
    const name = $("#name-input").value.trim();
    if (!name) {{ setText("#name-error", "Name is required"); return; }}
    if (bug !== "form") setText("#name-error", "");
    setText("#submitted-name", name);
  }});
  setText("#active-bug", known.includes(bug) ? bug : "");
}})();
"""


def _btn(label: str, testid: str) -> rx.Component:
    return button(label, variant="outline", data_testid=testid)


def _section(title: str, hint: str, *children: rx.Component) -> rx.Component:
    return rx.el.section(
        rx.el.h2(title, class_name="text-xl font-semibold"),
        rx.el.p(hint, class_name="text-sm text-muted-foreground"),
        *children,
        class_name="flex flex-col gap-4",
    )


def bombadil_page() -> rx.Component:
    """Render the Bombadil fixtures page."""
    return rx.el.main(
        rx.el.div(
            rx.el.h1(
                "Bombadil fixtures",
                class_name="text-4xl font-semibold tracking-tight",
            ),
            rx.el.p(
                "Widgets with stable selectors for property-based testing. "
                "Append ?bug=counter, notifications, form or leak to inject a defect.",
                class_name="text-muted-foreground",
            ),
            rx.el.p(
                id="active-bug",
                class_name="text-xs text-muted-foreground",
            ),
            class_name="flex flex-col gap-2",
        ),
        _section(
            "Counter",
            f"Invariant: the value stays within 0..{MAX_COUNTER}.",
            rx.el.div(
                rx.el.span(
                    "0",
                    id="counter-value",
                    class_name="text-3xl font-semibold tabular-nums",
                ),
                _btn("Increment", "counter-increment"),
                _btn("Decrement", "counter-decrement"),
                _btn("Reset", "counter-reset"),
                class_name="flex items-center gap-3",
            ),
        ),
        _section(
            "Notifications",
            f"Invariant: never more than {MAX_NOTIFICATIONS} are shown.",
            rx.el.div(
                _btn("Notify", "notify"),
                _btn("Dismiss all", "dismiss-all"),
                class_name="flex gap-3",
            ),
            rx.el.ul(id="notifications", class_name="flex flex-col gap-2"),
        ),
        _section(
            "Form validation",
            "Guarantee: the error message disappears once valid input is submitted.",
            rx.el.form(
                rx.el.input(
                    id="name-input",
                    placeholder="Your name",
                    max_length=40,
                    class_name="h-9 rounded-md border bg-transparent px-3 text-sm",
                ),
                button("Submit", type="submit", data_testid="name-submit"),
                id="name-form",
                class_name="flex gap-3",
            ),
            rx.el.p(
                id="name-error",
                role="alert",
                class_name="text-sm text-destructive",
            ),
            rx.el.p(id="submitted-name", class_name="text-sm"),
        ),
        _section(
            "Async loading",
            "Liveness: the spinner always goes away and data eventually appears.",
            _btn("Load data", "load-data"),
            rx.el.div(id="async-status"),
            rx.el.div(id="leak-bin", hidden=True),
        ),
        on_mount=rx.call_script(_SCRIPT),
        class_name="mx-auto flex max-w-3xl flex-col gap-12 px-6 py-16",
    )
