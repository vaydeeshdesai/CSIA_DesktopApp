from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Iterable, Mapping, cast


Row = dict[str, Any]


class Table(ttk.Frame):
    def __init__(
        self,
        master: tk.Widget,
        columns: list[tuple[str, str, int]],
        on_select: Callable[[Row], None] | None = None,
    ) -> None:
        super().__init__(master)
        self.columns = columns
        self.on_select = on_select
        self.sort_state: dict[str, bool] = {}
        self._build()

    def _build(self) -> None:
        col_ids = [col[0] for col in self.columns]
        self.tree = ttk.Treeview(self, columns=col_ids, show="headings", selectmode="browse")
        for col_id, label, width in self.columns:
            self.tree.heading(col_id, text=label, command=self._make_sort_command(col_id))
            self.tree.column(col_id, width=width, anchor="center")

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        if self.on_select:
            self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _on_select(self, _event: tk.Event[tk.Widget]) -> None:
        selected = self.get_selected()
        if selected and self.on_select:
            self.on_select(selected)

    def set_data(self, rows: Iterable[Mapping[str, Any]], row_id_key: str = "id") -> None:
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            values = [row.get(col[0], "") for col in self.columns]
            iid = str(row.get(row_id_key, ""))
            if iid:
                self.tree.insert("", "end", iid=iid, values=values)
            else:
                self.tree.insert("", "end", values=values)

    def get_selected(self) -> Row | None:
        selected = self.tree.selection()
        if not selected:
            return None
        iid = selected[0]
        values = cast(tuple[str, ...], self.tree.item(iid, "values"))
        data: Row = {self.columns[i][0]: values[i] for i in range(len(self.columns))}
        data["id"] = int(iid) if str(iid).isdigit() else iid
        return data

    def _make_sort_command(self, column: str) -> Callable[[], None]:
        return lambda: self._sort_by(column)

    def _sort_by(self, column: str) -> None:
        data = [(self.tree.set(k, column), k) for k in self.tree.get_children("")]
        is_numeric = True
        for val, _ in data:
            try:
                float(val)
            except ValueError:
                is_numeric = False
                break
        data.sort(key=lambda t: float(t[0]) if is_numeric else t[0])

        descending = self.sort_state.get(column, False)
        if descending:
            data.reverse()
        self.sort_state[column] = not descending

        for index, (_, k) in enumerate(data):
            self.tree.move(k, "", index)
