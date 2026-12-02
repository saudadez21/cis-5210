from __future__ import annotations

import argparse
import tkinter
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

import homework3

Point = tuple[int, int]
Scene = list[list[bool]]
PathT = list[Point]
ArrowShape = Literal["first", "last", "both"]


class Grid(tkinter.Canvas):
    def __init__(
        self,
        master: tkinter.Misc,
        scene: Scene,
        start_and_goal: list[Point | None],
    ) -> None:
        self.rows, self.cols = len(scene), len(scene[0])
        self.square_size = min(40, 500 / self.rows, 500 / self.cols)
        tkinter.Canvas.__init__(
            self,
            master,
            height=self.square_size * self.rows + 1,
            width=self.square_size * self.cols + 1,
            background="white",
        )
        self.draw_scene(scene)
        self.scene = scene
        self.start_and_goal = start_and_goal
        self.bind("<Button-1>", self.left_click)
        self.bind("<Button-2>", self.right_click)
        self.bind("<Button-3>", self.right_click)
        self.focus_set()
        self.configure(highlightthickness=0)

    def draw_scene(self, scene: Scene) -> None:
        for row in range(len(scene)):
            for col in range(len(scene[0])):
                x0, y0 = col * self.square_size, row * self.square_size
                x1, y1 = x0 + self.square_size, y0 + self.square_size
                self.create_rectangle(
                    x0,
                    y0,
                    x1,
                    y1,
                    width=1,
                    outline="black",
                    fill="gray50" if scene[row][col] else "white",
                )

    def transform(self, row: int, col: int) -> tuple[float, float]:
        x = self.square_size * (col + 0.5)
        y = self.square_size * (row + 0.5)
        return (x, y)

    def inverse_transform(self, event: tkinter.Event[tkinter.Misc]) -> Point:
        row = int(event.y / self.square_size)
        col = int(event.x / self.square_size)
        return (row, col)

    def left_click(self, event: tkinter.Event[tkinter.Misc]) -> None:
        row, col = point = self.inverse_transform(event)
        if (
            0 <= row < self.rows
            and 0 <= col < self.cols
            and not self.scene[row][col]
        ):
            self.delete("start")
            self.draw_point(point, color="red", tags="start")
            self.start_and_goal[0] = point
            if point == self.start_and_goal[1]:
                self.delete("goal")
                self.start_and_goal[1] = None

    def right_click(self, event: tkinter.Event[tkinter.Misc]) -> None:
        row, col = point = self.inverse_transform(event)
        if (
            0 <= row < self.rows
            and 0 <= col < self.cols
            and not self.scene[row][col]
        ):
            self.delete("goal")
            self.draw_point(point, color="green", tags="goal")
            self.start_and_goal[1] = point
            if point == self.start_and_goal[0]:
                self.delete("start")
                self.start_and_goal[0] = None

    def draw_point(
        self, point: Point, color: str = "black", tags: str = ""
    ) -> int:
        x, y = self.transform(point[0], point[1])
        radius = self.square_size / 4.0
        return self.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=color,
            tags=tags,
        )

    def draw_line(
        self,
        p: Point,
        q: Point,
        color: str = "black",
        width: int = 1,
        arrow: ArrowShape | None = None,
        tags: str = "",
    ) -> int:
        p_x, p_y = self.transform(p[0], p[1])
        q_x, q_y = self.transform(q[0], q[1])
        if arrow is None:
            return self.create_line(
                p_x,
                p_y,
                q_x,
                q_y,
                fill=color,
                width=width,
                tags=tags,
            )
        return self.create_line(
            p_x,
            p_y,
            q_x,
            q_y,
            fill=color,
            width=width,
            arrow=arrow,
            tags=tags,
        )

    def draw_path(self, path: Sequence[Point]) -> None:
        for p, q in zip(path, path[1:], strict=False):
            self.draw_line(
                p, q, color="blue", width=2, arrow=tkinter.LAST, tags="path"
            )

    def clear_paths(self) -> None:
        self.delete("path")


class GridNavigationGUI(tkinter.Frame):
    def __init__(self, master: tkinter.Misc, scene: Scene) -> None:
        tkinter.Frame.__init__(self, master)

        self.scene = scene
        self.start_and_goal: list[Point | None] = [None, None]

        self.canvas = Grid(self, scene, self.start_and_goal)
        self.canvas.pack(side=tkinter.LEFT, padx=1, pady=1)

        menu = tkinter.Frame(self)

        tkinter.Label(
            menu, text="Left click to specify the start point."
        ).pack(padx=1, pady=1, anchor=tkinter.W)
        tkinter.Label(
            menu, text="Right click to specify the goal point."
        ).pack(padx=1, pady=1, anchor=tkinter.W)

        tkinter.Button(
            menu, text="Find Path", command=self.find_path_click
        ).pack(fill=tkinter.X, padx=1, pady=1)
        tkinter.Button(
            menu, text="Clear Paths", command=self.clear_paths_click
        ).pack(fill=tkinter.X, padx=1, pady=1)

        menu.pack(side=tkinter.RIGHT)

    def find_path_click(self) -> None:
        start, goal = self.start_and_goal
        if start is not None and goal is not None:
            path = homework3.find_path(start, goal, self.scene)
            if path:
                self.canvas.draw_path(path)

    def clear_paths_click(self) -> None:
        self.canvas.clear_paths()


def load_scene(scene_path: Path) -> Scene | None:
    scene: Scene = []
    with open(scene_path) as infile:
        for row, line in enumerate(infile, start=1):
            scene.append([])
            for col, char in enumerate(line.strip(), start=1):
                if char == ".":
                    scene[-1].append(False)
                elif char == "X":
                    scene[-1].append(True)
                else:
                    print(
                        "Unrecognized character '%s' at line %d, column %d"
                        % (char, row, col)
                    )
                    return None
    if len(scene) < 1:
        print("Scene must have at least one row")
        return None
    if len(scene[0]) < 1:
        print("Scene must have at least one column")
        return None
    if not all(len(row) == len(scene[0]) for row in scene):
        print("Not all rows are of equal length")
        return None
    return scene


def main() -> None:
    p = argparse.ArgumentParser(prog="Homework 3 Grid Navigation GUI")
    p.add_argument(
        "scene_path",
        type=Path,
        help="Path to the scene text file. '.' = empty, 'X' = obstacle.",
    )
    a = p.parse_args()

    if not a.scene_path.exists():
        raise SystemExit(f"Scene file not found: {a.scene_path}")
    if not a.scene_path.is_file():
        raise SystemExit(f"Not a file: {a.scene_path}")

    scene = load_scene(a.scene_path)
    if scene is None:
        raise SystemExit(f"Invalid scene file: {a.scene_path}")

    root = tkinter.Tk()
    root.title("Grid Navigation")
    GridNavigationGUI(root, scene).pack()
    root.resizable(height=False, width=False)
    root.mainloop()


if __name__ == "__main__":
    main()
